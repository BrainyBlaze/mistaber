# core/engine/engine.py
"""HsrsEngine - Main interface for halachic reasoning."""

from pathlib import Path
from typing import Any, Dict, List, Optional, Set, Tuple, Union

try:
    import clingo
except ImportError:
    raise ImportError("clingo is required. Install with: pip install clingo")

from mistaber.engine.kripke import WorldManager
from mistaber.engine.completeness import CompletenessChecker, MissingFact
from mistaber.engine.config import EngineConfig


class HsrsEngine:
    """
    Main engine for halachic symbolic reasoning.

    Provides query interface for multi-world reasoning using
    Kripke semantics.
    """

    def __init__(
        self,
        ontology_path: Path,
        default_world: str = "base"
    ):
        """
        Initialize the engine.

        Args:
            ontology_path: Path to ontology directory
            default_world: Default world for queries
        """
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
        self._ctl = clingo.Control(["--warn=none"])

        # Load schema files
        schema_dir = self.ontology_path / "schema"
        if schema_dir.exists():
            for lp_file in schema_dir.glob("*.lp"):
                self._ctl.load(str(lp_file))

        # Load base ontology files
        base_dir = self.ontology_path / "base"
        if base_dir.exists():
            for lp_file in base_dir.glob("*.lp"):
                self._ctl.load(str(lp_file))

        # Load world definitions
        worlds_dir = self.ontology_path / "worlds"
        if worlds_dir.exists():
            for lp_file in worlds_dir.glob("*.lp"):
                self._ctl.load(str(lp_file))

        # Load safek rules
        safek_path = self.ontology_path.parent / "engine" / "safek.lp"
        if safek_path.exists():
            self._ctl.load(str(safek_path))

        # Load priority/override rules
        priorities_path = self.ontology_path.parent / "engine" / "priorities.lp"
        if priorities_path.exists():
            self._ctl.load(str(priorities_path))

        # Load interpretation layer rules
        interpretations_path = self.ontology_path.parent / "engine" / "interpretations.lp"
        if interpretations_path.exists():
            self._ctl.load(str(interpretations_path))

        # Load individual commentator interpretations
        interpretations_dir = self.ontology_path / "interpretations"
        if interpretations_dir.exists():
            for lp_file in interpretations_dir.glob("*.lp"):
                self._ctl.load(str(lp_file))

        # Ground the program
        self._ctl.ground([("base", [])])
        self._is_loaded = True

    def configure(
        self,
        world: Optional[str] = None,
        interpretation_precedence: Optional[List[str]] = None,
        safek_resolution: Optional[str] = None,
        context: Optional[str] = None,
        policy: Optional[Dict[str, str]] = None
    ) -> "HsrsEngine":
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

        # Extract predicate name for query
        pred_name = atom.split("(")[0]

        # Parse expected arguments from the atom pattern
        if "(" in atom:
            args_str = atom.split("(")[1].rstrip(")")
            expected_args = [a.strip() for a in args_str.split(",")]
        else:
            expected_args = []

        # For ground atoms (no variables), check if ANY result was found
        has_variables = any(arg and arg[0].isupper() for arg in expected_args)

        if not has_variables:
            # Ground atom - need to check exact match in model
            with self._ctl.solve(yield_=True) as handle:
                for model in handle:
                    for model_atom in model.symbols(shown=True):
                        if str(model_atom) == atom:
                            return True
                    break
            return False

        # For patterns with variables, check if we got any results
        results = self.query(atom)
        return len(results) > 0

    def query(
        self,
        pattern: str,
        policy: Optional[Dict[str, str]] = None
    ) -> List[Dict[str, Any]]:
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

        # Merge policy with config (query policy overrides config policy)
        effective_policy = {**self._config.policy, **(policy or {})}

        # Parse pattern to extract predicate and variables
        # Simple parsing for now - assumes pattern like "pred(X, Y, ...)"
        pred_name = pattern.split("(")[0]

        results = []
        with self._ctl.solve(yield_=True) as handle:
            for model in handle:
                for atom in model.symbols(shown=True):
                    if atom.name == pred_name:
                        # Extract variable bindings
                        binding = {}
                        args = pattern.split("(")[1].rstrip(")").split(",")
                        args = [a.strip() for a in args]

                        for i, arg in enumerate(args):
                            if arg and arg[0].isupper():
                                # It's a variable
                                if i < len(atom.arguments):
                                    binding[arg] = str(atom.arguments[i])

                        if binding:
                            results.append(binding)
                break  # Only need one model for basic queries

        return results

    def compare(
        self,
        pattern: str,
        worlds: Optional[List[str]] = None,
        policy: Optional[Dict[str, str]] = None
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

        # Merge policy with config (query policy overrides config policy)
        effective_policy = {**self._config.policy, **(policy or {})}

        # Get all worlds if not specified
        if worlds is None:
            world_results = self.query("world(W)")
            worlds = [r["W"] for r in world_results]

        comparison = {}
        for world in worlds:
            # Query holds/2 for this world
            world_results = []
            pred_name = pattern.split("(")[0]

            # Check if pattern is holds(inner_pattern, W)
            is_holds_pattern = pred_name == "holds"
            if is_holds_pattern:
                # Extract inner pattern from holds(inner_pattern, W)
                inner_start = pattern.index("(") + 1
                # Find matching close paren for inner pattern
                paren_depth = 0
                inner_end = inner_start
                for i, c in enumerate(pattern[inner_start:], inner_start):
                    if c == "(":
                        paren_depth += 1
                    elif c == ")":
                        if paren_depth == 0:
                            inner_end = i
                            break
                        paren_depth -= 1
                    elif c == "," and paren_depth == 0:
                        inner_end = i
                        break
                inner_pattern = pattern[inner_start:inner_end]
                inner_pred_name = inner_pattern.split("(")[0]

            with self._ctl.solve(yield_=True) as handle:
                for model in handle:
                    for atom in model.symbols(shown=True):
                        if atom.name == "holds" and len(atom.arguments) == 2:
                            prop = atom.arguments[0]
                            w = str(atom.arguments[1])

                            # For holds patterns, match inner predicate
                            # For non-holds patterns, this branch won't match pred_name
                            target_pred = inner_pred_name if is_holds_pattern else pred_name
                            if w == world and prop.name == target_pred:
                                # Extract bindings from inner pattern
                                binding = {"_world": world}
                                if is_holds_pattern:
                                    # Parse args from inner pattern
                                    args_str = inner_pattern.split("(")[1].rstrip(")")
                                    args = [a.strip() for a in args_str.split(",")]
                                else:
                                    args = pattern.split("(")[1].rstrip(")").split(",")
                                    args = [a.strip() for a in args]

                                for i, arg in enumerate(args):
                                    if arg and arg[0].isupper():
                                        if i < len(prop.arguments):
                                            binding[arg] = str(prop.arguments[i])

                                world_results.append(binding)
                        elif atom.name == pred_name and not is_holds_pattern:
                            # Direct query (not via holds)
                            binding = {"_world": world}
                            args = pattern.split("(")[1].rstrip(")").split(",")
                            args = [a.strip() for a in args]

                            for i, arg in enumerate(args):
                                if arg and arg[0].isupper():
                                    if i < len(atom.arguments):
                                        binding[arg] = str(atom.arguments[i])

                            world_results.append(binding)
                    break

            comparison[world] = world_results

        return comparison

    def analyze(
        self,
        scenario: str,
        world: Optional[str] = None,
        policy: Optional[Dict[str, str]] = None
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

        # Merge policy with config (query policy overrides config policy)
        effective_policy = {**self._config.policy, **(policy or {})}

        world = world or self.default_world

        # Create a fresh control for scenario analysis
        scenario_ctl = clingo.Control(["--warn=none"])

        # Load all ontology files
        schema_dir = self.ontology_path / "schema"
        if schema_dir.exists():
            for lp_file in schema_dir.glob("*.lp"):
                scenario_ctl.load(str(lp_file))

        base_dir = self.ontology_path / "base"
        if base_dir.exists():
            for lp_file in base_dir.glob("*.lp"):
                scenario_ctl.load(str(lp_file))

        worlds_dir = self.ontology_path / "worlds"
        if worlds_dir.exists():
            for lp_file in worlds_dir.glob("*.lp"):
                scenario_ctl.load(str(lp_file))

        # Load safek rules
        safek_path = self.ontology_path.parent / "engine" / "safek.lp"
        if safek_path.exists():
            scenario_ctl.load(str(safek_path))

        # Load priority/override rules
        priorities_path = self.ontology_path.parent / "engine" / "priorities.lp"
        if priorities_path.exists():
            scenario_ctl.load(str(priorities_path))

        # Load interpretation layer rules
        interpretations_path = self.ontology_path.parent / "engine" / "interpretations.lp"
        if interpretations_path.exists():
            scenario_ctl.load(str(interpretations_path))

        # Load individual commentator interpretations
        interpretations_dir = self.ontology_path / "interpretations"
        if interpretations_dir.exists():
            for lp_file in interpretations_dir.glob("*.lp"):
                scenario_ctl.load(str(lp_file))

        # Add the scenario
        scenario_ctl.add("scenario", [], scenario)

        # Ground everything
        scenario_ctl.ground([("base", []), ("scenario", [])])

        # Solve and collect results
        atoms = []
        with scenario_ctl.solve(yield_=True) as handle:
            for model in handle:
                atoms = [str(a) for a in model.symbols(shown=True)]
                break

        return {
            "world": world,
            "atoms": atoms,
            "scenario": scenario.strip()
        }

    def query_preferred(
        self,
        pattern: str,
        world: Optional[str] = None
    ) -> List[Dict[str, Any]]:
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
        import subprocess
        import tempfile
        import os

        if not self._is_loaded:
            raise RuntimeError("Ontology not loaded")

        world = world or self.default_world

        # Check if asprin is available
        asprin_available = self._check_asprin_available()

        if not asprin_available:
            # Fall back to regular query if asprin not available
            return self.query(pattern)

        # Build combined program for asprin
        program_parts = []

        # Load all ontology files
        for lp_dir in ["schema", "base", "worlds"]:
            dir_path = self.ontology_path / lp_dir
            if dir_path.exists():
                for lp_file in sorted(dir_path.glob("*.lp")):
                    program_parts.append(lp_file.read_text())

        # Load engine rules
        engine_dir = self.ontology_path.parent / "engine"
        for engine_file in ["safek.lp", "priorities.lp", "preferences.lp"]:
            engine_path = engine_dir / engine_file
            if engine_path.exists():
                program_parts.append(engine_path.read_text())

        # Add world context fact
        program_parts.append(f"query_world({world}).")

        # Write combined program to temp file
        with tempfile.NamedTemporaryFile(
            mode='w',
            suffix='.lp',
            delete=False
        ) as f:
            f.write("\n".join(program_parts))
            temp_path = f.name

        try:
            # Run asprin with optimization
            result = subprocess.run(
                ["asprin", temp_path, "--opt-mode=optN", "-n", "1"],
                capture_output=True,
                text=True,
                timeout=30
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
        try:
            result = subprocess.run(
                ["asprin", "--version"],
                capture_output=True,
                text=True,
                timeout=5
            )
            return result.returncode == 0
        except (FileNotFoundError, subprocess.TimeoutExpired):
            return False

    def _parse_asprin_output(
        self,
        output: str,
        pattern: str
    ) -> List[Dict[str, Any]]:
        """Parse asprin output and extract matching atoms.

        asprin output format includes "Answer: N" lines followed by atom lists,
        and potentially "OPTIMUM FOUND" markers for optimal solutions.

        Args:
            output: Raw stdout from asprin
            pattern: ASP atom pattern to match

        Returns:
            List of dicts with variable bindings for matching atoms.
        """
        results = []
        pred_name = pattern.split("(")[0]

        # Extract pattern arguments for variable binding
        if "(" in pattern:
            pattern_args_str = pattern.split("(")[1].rstrip(")")
            pattern_args = [a.strip() for a in pattern_args_str.split(",")]
        else:
            pattern_args = []

        # Track which answer sets we've seen
        # asprin outputs multiple answer sets, we want the optimal one
        # (the last one before OPTIMUM FOUND or the last one overall)
        answer_atoms = []
        current_answer = []
        in_answer = False

        for line in output.split("\n"):
            line = line.strip()

            # Skip empty lines
            if not line:
                continue

            # Detect answer set start
            if line.startswith("Answer:"):
                if current_answer:
                    answer_atoms = current_answer
                current_answer = []
                in_answer = True
                continue

            # Skip info/status lines
            if line.startswith("OPTIMUM") or line.startswith("SATISFIABLE"):
                if current_answer:
                    answer_atoms = current_answer
                continue

            # Parse atoms from answer line
            if in_answer and not line.startswith("%"):
                # Remove inline comments
                comment_pos = line.find('%')
                if comment_pos >= 0:
                    line = line[:comment_pos]
                line = line.strip()
                if line:
                    # Split atoms by whitespace
                    atoms = line.split()
                    current_answer.extend(atoms)

        # Use the last answer set if we have one
        if current_answer:
            answer_atoms = current_answer

        # Now extract matching atoms
        for atom_str in answer_atoms:
            # Check if this atom matches our predicate
            if atom_str.startswith(pred_name + "("):
                # Extract arguments from atom - handle nested parens correctly
                pred_end = atom_str.find('(')
                if pred_end > 0 and atom_str.endswith(')'):
                    args_str = atom_str[pred_end+1:-1]  # Everything between outer parens
                    # Handle nested terms carefully
                    atom_args = self._parse_atom_args(args_str)

                    # Create binding dict
                    binding = {}
                    for i, parg in enumerate(pattern_args):
                        # Check if it's a variable (starts with uppercase)
                        if parg and parg[0].isupper() and i < len(atom_args):
                            binding[parg] = atom_args[i]

                    if binding:
                        results.append(binding)

        return results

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
            if char == '(' :
                paren_depth += 1
                current.append(char)
            elif char == ')':
                paren_depth -= 1
                current.append(char)
            elif char == ',' and paren_depth == 0:
                args.append(''.join(current).strip())
                current = []
            else:
                current.append(char)

        # Don't forget the last argument
        if current:
            args.append(''.join(current).strip())

        return args

    def explain(
        self,
        atom: str,
        world: Optional[str] = None,
        additional_facts: str = ""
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
            >>> engine = HsrsEngine(ontology_path)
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
        self,
        query: str,
        facts: Union[Set[str], List[str]]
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
            >>> engine = HsrsEngine(ontology_path)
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
        additional_facts: Optional[Union[Set[str], List[str]]] = None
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
            >>> engine = HsrsEngine(ontology_path)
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
            facts = set(additional_facts) if not isinstance(additional_facts, set) else additional_facts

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
                "query": pattern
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
            "query": pattern
        }

    def _extract_pattern_matches(
        self,
        pattern: str,
        atoms: List[str]
    ) -> List[Dict[str, Any]]:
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
