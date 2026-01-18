# core/engine/xclingo_explain.py
"""xclingo2-based explanation generation for HSRS derivations.

This module provides integration with xclingo2 to generate explanation trees
(derivation traces) for ASP atoms. It extracts derivation trees showing why
conclusions were derived, including support from rules and facts.

xclingo2 uses trace annotations in ASP programs to produce human-readable
explanations. This module:
1. Collects ontology files and builds an xclingo-compatible program
2. Adds automatic tracing annotations where needed
3. Runs xclingo to produce explanation graphs
4. Parses the output into structured DerivationNode trees
5. Falls back to basic explanation info when xclingo is unavailable
"""

from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple
import re
import subprocess
import tempfile
import os


@dataclass
class DerivationNode:
    """
    Represents a node in a derivation tree.

    Each node corresponds to an atom in the explanation, showing:
    - The derived atom
    - The label/description from trace annotations
    - The rule that derived it (if identifiable)
    - Source citations (makor) if present
    - Child nodes representing the supporting atoms

    This structure mirrors the xclingo ASCII tree output format
    but provides programmatic access to the derivation structure.
    """

    atom: str
    label: str = ""
    rule_id: str = ""
    world: str = ""
    madrega: str = ""
    makor: List[str] = field(default_factory=list)
    certainty: str = "vadai"
    children: List["DerivationNode"] = field(default_factory=list)
    depth: int = 0

    def to_dict(self) -> Dict[str, Any]:
        """
        Convert the derivation node to a dictionary representation.

        Returns:
            Dictionary containing all node attributes including
            recursively converted children.
        """
        return {
            "atom": self.atom,
            "label": self.label,
            "rule_id": self.rule_id,
            "world": self.world,
            "madrega": self.madrega,
            "makor": self.makor,
            "certainty": self.certainty,
            "children": [child.to_dict() for child in self.children],
            "depth": self.depth
        }

    def to_text(self, indent: str = "  ", current_depth: int = 0) -> str:
        """
        Convert the derivation node to a human-readable text representation.

        Args:
            indent: String to use for each indentation level
            current_depth: Current recursion depth for indentation

        Returns:
            Multi-line string representation of the derivation tree
        """
        prefix = indent * current_depth
        lines = []

        # Build the node description
        if self.label:
            lines.append(f"{prefix}{self.label}")
        else:
            lines.append(f"{prefix}{self.atom}")

        if self.rule_id:
            lines.append(f"{prefix}  Rule: {self.rule_id}")
        if self.world:
            lines.append(f"{prefix}  World: {self.world}")
        if self.madrega:
            lines.append(f"{prefix}  Madrega: {self.madrega}")
        if self.makor:
            lines.append(f"{prefix}  Sources: {', '.join(self.makor)}")
        if self.certainty != "vadai":
            lines.append(f"{prefix}  Certainty: {self.certainty}")

        # Recursively render children
        for child in self.children:
            lines.append(child.to_text(indent, current_depth + 1))

        return "\n".join(lines)


class XclingoExplainer:
    """
    Generates explanations for ASP derivations using xclingo2.

    This class wraps xclingo2 to produce explanation trees for atoms
    derived by the HSRS ontology. It handles:
    - Checking xclingo availability
    - Building combined ASP programs with trace annotations
    - Running xclingo and parsing output
    - Falling back gracefully when xclingo is unavailable

    Attributes:
        ontology_path: Path to the ontology directory
        _xclingo_available: Cached result of xclingo availability check
    """

    def __init__(self, ontology_path: Path):
        """
        Initialize the explainer.

        Args:
            ontology_path: Path to the ontology directory containing
                          schema/, base/, and worlds/ subdirectories
        """
        self.ontology_path = Path(ontology_path)
        self._xclingo_available: Optional[bool] = None

    def _check_xclingo_available(self) -> bool:
        """
        Check if xclingo is available on the system.

        Returns:
            True if xclingo can be executed, False otherwise.
        """
        if self._xclingo_available is not None:
            return self._xclingo_available

        try:
            result = subprocess.run(
                ["xclingo", "--version"],
                capture_output=True,
                text=True,
                timeout=5
            )
            self._xclingo_available = result.returncode == 0
        except (FileNotFoundError, subprocess.TimeoutExpired):
            self._xclingo_available = False

        return self._xclingo_available

    def explain(
        self,
        atom: str,
        world: str = "base",
        additional_facts: str = ""
    ) -> Dict[str, Any]:
        """
        Generate an explanation for why an atom holds.

        This is the main entry point for explanation generation. It attempts
        to use xclingo2 for detailed derivation trees, falling back to
        basic explanation info if xclingo is unavailable.

        Args:
            atom: The atom to explain (e.g., "world(base)", "forbidden(W,A,S,C)")
            world: The world context for the explanation
            additional_facts: Additional ASP facts to include in the program

        Returns:
            Dictionary containing:
            - atom: The queried atom
            - world: The world context
            - using_xclingo: Whether xclingo was used
            - derivation: DerivationNode tree (if xclingo available)
            - tree: Text representation of the derivation tree
            - raw_output: Raw xclingo output (if available)
        """
        if not self._check_xclingo_available():
            return self._fallback_explanation(atom, world, additional_facts)

        return self._xclingo_explanation(atom, world, additional_facts)

    def _xclingo_explanation(
        self,
        atom: str,
        world: str,
        additional_facts: str
    ) -> Dict[str, Any]:
        """
        Generate explanation using xclingo2.

        Args:
            atom: The atom to explain
            world: The world context
            additional_facts: Additional ASP facts

        Returns:
            Dictionary with explanation results
        """
        # Build the combined program
        program_parts = []

        # Load ontology files
        for subdir in ["schema", "base", "worlds"]:
            dir_path = self.ontology_path / subdir
            if dir_path.exists():
                for lp_file in sorted(dir_path.glob("*.lp")):
                    content = lp_file.read_text()
                    program_parts.append(f"% From {lp_file.name}")
                    program_parts.append(content)

        # Load engine rules (safek, priorities, preferences)
        engine_dir = self.ontology_path.parent / "engine"
        for engine_file in ["safek.lp", "priorities.lp", "preferences.lp"]:
            engine_path = engine_dir / engine_file
            if engine_path.exists():
                content = engine_path.read_text()
                program_parts.append(f"% From {engine_file}")
                program_parts.append(content)

        # Add additional facts
        if additional_facts:
            program_parts.append("% Additional facts")
            program_parts.append(additional_facts)

        # Add world context
        program_parts.append(f"% Query context")
        program_parts.append(f"query_world({world}).")

        # Add show_trace directive for the target atom
        # xclingo syntax: %!show_trace{atom}.
        program_parts.append(f"%!show_trace{{{atom}}}.")

        # Combine program
        full_program = "\n".join(program_parts)

        # Write to temp file and run xclingo
        raw_output = ""
        tree_text = ""
        derivation = None

        try:
            with tempfile.NamedTemporaryFile(
                mode='w',
                suffix='.lp',
                delete=False
            ) as f:
                f.write(full_program)
                temp_path = f.name

            # Run xclingo with auto-tracing
            result = subprocess.run(
                [
                    "xclingo", temp_path,
                    "--auto-tracing=all",
                    "--output=ascii-trees",
                    "-n", "1", "3"  # 1 model, up to 3 explanations
                ],
                capture_output=True,
                text=True,
                timeout=30
            )

            raw_output = result.stdout + result.stderr

            # Parse the output into a derivation tree
            derivation = self._parse_xclingo_output(raw_output, atom)
            if derivation:
                tree_text = derivation.to_text()

        except (subprocess.TimeoutExpired, FileNotFoundError, OSError) as e:
            raw_output = f"Error running xclingo: {e}"
        finally:
            try:
                os.unlink(temp_path)
            except (OSError, NameError):
                pass

        return {
            "atom": atom,
            "world": world,
            "using_xclingo": True,
            "derivation": derivation.to_dict() if derivation else None,
            "tree": tree_text,
            "raw_output": raw_output
        }

    def _parse_xclingo_output(
        self,
        output: str,
        atom: str
    ) -> Optional[DerivationNode]:
        """
        Parse xclingo ASCII tree output into a DerivationNode tree.

        xclingo ASCII tree format looks like:
        ##Explanation: 1.1
          *
          |__"label for derived atom"
          |  |__"label for supporting atom"

        Args:
            output: Raw xclingo stdout/stderr
            atom: The atom being explained

        Returns:
            DerivationNode tree or None if parsing fails
        """
        lines = output.split("\n")
        explanation_lines = []
        in_explanation = False

        # Extract lines belonging to explanations
        for line in lines:
            if line.strip().startswith("##Explanation:"):
                in_explanation = True
                explanation_lines = []
                continue
            if in_explanation:
                if line.strip().startswith("##Total") or line.strip().startswith("Models:"):
                    break
                explanation_lines.append(line)

        if not explanation_lines:
            # No explanation found, create a basic node
            return DerivationNode(
                atom=atom,
                label=f"No derivation trace available for {atom}"
            )

        # Parse the tree structure
        return self._parse_tree_lines(explanation_lines, atom)

    def _parse_tree_lines(
        self,
        lines: List[str],
        root_atom: str
    ) -> DerivationNode:
        """
        Parse xclingo tree lines into a DerivationNode structure.

        Args:
            lines: Lines from the explanation output
            root_atom: The root atom being explained

        Returns:
            DerivationNode tree
        """
        if not lines:
            return DerivationNode(atom=root_atom, label="Empty derivation")

        # Stack-based parsing for the tree structure
        # Format: indentation indicates depth, |__ prefix indicates node
        root = DerivationNode(atom=root_atom, label=root_atom, depth=0)
        node_stack: List[Tuple[int, DerivationNode]] = [(0, root)]

        for line in lines:
            if not line.strip():
                continue

            # Skip the root marker "*"
            if line.strip() == "*":
                continue

            # Extract the label from the line
            label = self._extract_trace_content(line)
            if not label:
                continue

            # Calculate depth based on indentation
            # Each level is typically 3 characters (|__)
            stripped = line.lstrip()
            indent = len(line) - len(stripped)
            depth = max(1, indent // 3)

            # Extract atom and metadata from label if possible
            atom, rule_id, makor = self._parse_label_metadata(label)

            # Create new node
            new_node = DerivationNode(
                atom=atom or label,
                label=label,
                rule_id=rule_id,
                makor=makor,
                depth=depth
            )

            # Find parent node by backtracking stack to appropriate depth
            while node_stack and node_stack[-1][0] >= depth:
                node_stack.pop()

            if node_stack:
                parent_node = node_stack[-1][1]
                parent_node.children.append(new_node)

            node_stack.append((depth, new_node))

        return root

    def _extract_trace_content(self, line: str) -> str:
        """
        Extract the trace label content from an xclingo output line.

        xclingo format: |__"trace label content"

        Args:
            line: A line from xclingo ASCII tree output

        Returns:
            The extracted trace content, or empty string if not found
        """
        # Pattern matches quoted content after |__
        match = re.search(r'\|__"([^"]*)"', line)
        if match:
            return match.group(1)

        # Also try without quotes for auto-traced atoms
        match = re.search(r'\|__(\S+)', line)
        if match:
            return match.group(1)

        return ""

    def _parse_label_metadata(
        self,
        label: str
    ) -> Tuple[str, str, List[str]]:
        """
        Extract structured metadata from a trace label.

        Labels may contain encoded information like:
        - Atom representation
        - Rule IDs (r_rule_name)
        - Source citations (sa(X:Y:Z))

        Args:
            label: The trace label string

        Returns:
            Tuple of (atom, rule_id, makor_list)
        """
        atom = label
        rule_id = ""
        makor: List[str] = []

        # Try to extract rule ID (pattern: r_something or rule_something)
        rule_match = re.search(r'\b(r_\w+|rule_\w+)\b', label)
        if rule_match:
            rule_id = rule_match.group(1)

        # Try to extract source citations (pattern: sa(X:Y:Z) or makor(...))
        source_pattern = r'(?:sa|makor)\([^)]+\)'
        sources = re.findall(source_pattern, label, re.IGNORECASE)
        if sources:
            makor = sources

        # Try to extract atom if it looks like a predicate
        atom_match = re.match(r'^(\w+\([^)]*\))', label)
        if atom_match:
            atom = atom_match.group(1)

        return atom, rule_id, makor

    def _fallback_explanation(
        self,
        atom: str,
        world: str,
        additional_facts: str
    ) -> Dict[str, Any]:
        """
        Generate a basic explanation when xclingo is unavailable.

        This provides minimal explanation functionality by running
        a regular clingo query and reporting the result.

        Args:
            atom: The atom to explain
            world: The world context
            additional_facts: Additional ASP facts

        Returns:
            Dictionary with basic explanation info
        """
        import clingo

        # Build a simple program to check if the atom holds
        program_parts = []

        # Load ontology files
        for subdir in ["schema", "base", "worlds"]:
            dir_path = self.ontology_path / subdir
            if dir_path.exists():
                for lp_file in sorted(dir_path.glob("*.lp")):
                    program_parts.append(lp_file.read_text())

        # Load engine rules
        engine_dir = self.ontology_path.parent / "engine"
        for engine_file in ["safek.lp", "priorities.lp"]:
            engine_path = engine_dir / engine_file
            if engine_path.exists():
                program_parts.append(engine_path.read_text())

        # Add additional facts
        if additional_facts:
            program_parts.append(additional_facts)

        full_program = "\n".join(program_parts)

        # Check if atom holds using clingo
        atom_holds = False
        found_atoms: List[str] = []

        try:
            ctl = clingo.Control(["--warn=none"])
            ctl.add("base", [], full_program)
            ctl.ground([("base", [])])

            with ctl.solve(yield_=True) as handle:
                for model in handle:
                    found_atoms = [str(a) for a in model.symbols(shown=True)]
                    # Check if our atom (or a matching pattern) is in the model
                    if atom in [str(a) for a in model.symbols(atoms=True)]:
                        atom_holds = True
                    break
        except Exception as e:
            found_atoms = [f"Error: {e}"]

        # Create a basic derivation node
        derivation = DerivationNode(
            atom=atom,
            label=f"{atom} (fallback explanation - xclingo not available)",
            world=world
        )

        return {
            "atom": atom,
            "world": world,
            "using_xclingo": False,
            "atom_holds": atom_holds,
            "derivation": derivation.to_dict(),
            "tree": derivation.to_text(),
            "model_atoms": found_atoms[:20],  # Limit for readability
            "note": "xclingo not available, using basic clingo verification"
        }
