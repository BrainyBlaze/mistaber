# mistaber/engine/xclingo_explain.py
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

import os
import re
import subprocess
import sys
import tempfile
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

from mistaber.engine.external_tools import find_tool

_INCLUDE_RE = re.compile(r'^\s*#include\s+"([^"]+)"\s*\.\s*$')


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
            "depth": self.depth,
        }

    def to_text(self, prefix: str = "", is_last: bool = True, is_root: bool = True) -> str:
        """
        Convert the derivation node to a human-readable tree representation.

        Uses box-drawing characters (├──, └──, │) for visual hierarchy.

        Args:
            prefix: Accumulated prefix string for the current line
            is_last: Whether this node is the last child of its parent
            is_root: Whether this is the root node

        Returns:
            Multi-line string representation of the derivation tree
        """
        lines = []

        # Node text
        node_text = self.label if self.label else self.atom

        if is_root:
            lines.append(node_text)
        else:
            connector = "└── " if is_last else "├── "
            lines.append(f"{prefix}{connector}{node_text}")

        # Metadata lines
        child_prefix = prefix if is_root else (prefix + ("    " if is_last else "│   "))
        if self.rule_id:
            lines.append(f"{child_prefix}    Rule: {self.rule_id}")
        if self.makor:
            lines.append(f"{child_prefix}    Sources: {', '.join(self.makor)}")

        # Recursively render children
        for i, child in enumerate(self.children):
            is_child_last = i == len(self.children) - 1
            lines.append(child.to_text(child_prefix, is_child_last, is_root=False))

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

    def _collect_program_files(self) -> List[str]:
        """Collect ontology + engine file paths for clingo/xclingo.

        Important: we pass real file paths (not concatenated text) so `#include`
        directives in ontology files resolve relative to their source location.
        """
        files: List[str] = []

        # Load ontology files
        for subdir in ("schema", "base", "worlds"):
            dir_path = self.ontology_path / subdir
            if dir_path.exists():
                files.extend(str(p) for p in sorted(dir_path.glob("*.lp")))

        # Load engine rules from ontology/engine/ (generated by DSL build pipeline).
        engine_dir = self.ontology_path / "engine"
        for engine_file in ("safek.lp", "priorities.lp", "interpretations.lp", "policy.lp"):
            engine_path = engine_dir / engine_file
            if engine_path.exists():
                files.append(str(engine_path))

        # Load individual commentator interpretations
        interpretations_dir = self.ontology_path / "interpretations"
        if interpretations_dir.exists():
            files.extend(str(p) for p in sorted(interpretations_dir.glob("*.lp")))

        # Load corpus rules (derived helpers, classification rules, metadata)
        corpus_dir = self.ontology_path / "corpus"
        if corpus_dir.exists():
            files.extend(str(p) for p in sorted(corpus_dir.rglob("*.lp")))

        return files

    def _expand_includes(self, path: Path, seen: set[Path]) -> str:
        """Inline `#include` directives for xclingo compatibility.

        xclingo parses programs via clingo's AST pipeline, which resolves include
        paths relative to the current working directory instead of the including
        file. The Mistaber ontology uses relative `#include` statements, so we
        pre-expand them to a single self-contained program for xclingo.
        """
        resolved = path.resolve()
        if resolved in seen:
            return ""
        seen.add(resolved)

        text = resolved.read_text()
        out: List[str] = [f"% BEGIN INCLUDE {resolved}"]
        for raw_line in text.splitlines():
            # Strip trailing ASP comments for include detection, but keep the
            # original line when emitting.
            probe = raw_line.split("%", 1)[0].strip()
            m = _INCLUDE_RE.match(probe)
            if m:
                inc_rel = m.group(1)
                inc_path = (resolved.parent / inc_rel).resolve()
                out.append(self._expand_includes(inc_path, seen))
                continue
            out.append(raw_line)
        out.append(f"% END INCLUDE {resolved}")
        return "\n".join(out) + "\n"

    def _render_xclingo_program(self, atom: str, world: str, additional_facts: str) -> str:
        """Render a single self-contained ASP program for xclingo."""
        seen: set[Path] = set()
        parts: List[str] = []

        for p in self._collect_program_files():
            parts.append(self._expand_includes(Path(p), seen))

        # Inject engine runtime config facts — without these the ontology
        # constraints are UNSATISFIABLE (no world/context/policy selected).
        from mistaber.engine.config import EngineConfig

        parts.append("% Engine runtime configuration")
        parts.append(EngineConfig().to_asp_facts())

        if additional_facts.strip():
            parts.append("% Additional facts")
            parts.append(additional_facts.strip())

        parts.append("% Query context")
        parts.append(f"query_world({world}).")
        parts.append(f"%!show_trace{{{atom}}}.")

        combined = "\n".join(parts) + "\n"
        # Strip %!trace_rule annotations from compiled .lp files — they
        # conflict with --auto-tracing=all which we always pass to xclingo.
        import re

        combined = re.sub(r"^%!trace_rule\b.*\n?", "", combined, flags=re.MULTILINE)
        return combined

    def _check_xclingo_available(self) -> bool:
        """
        Check if xclingo is available on the system.

        Returns:
            True if xclingo can be executed, False otherwise.
        """
        if self._xclingo_available is not None:
            return self._xclingo_available

        xclingo_bin = find_tool("xclingo")
        if xclingo_bin is None:
            self._xclingo_available = False
            return self._xclingo_available

        try:
            result = subprocess.run(
                [xclingo_bin, "--version"], capture_output=True, text=True, timeout=5
            )
            self._xclingo_available = result.returncode == 0
        except (FileNotFoundError, subprocess.TimeoutExpired):
            self._xclingo_available = False

        return self._xclingo_available

    def explain(self, atom: str, world: str = "base", additional_facts: str = "") -> Dict[str, Any]:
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

    def _xclingo_explanation(self, atom: str, world: str, additional_facts: str) -> Dict[str, Any]:
        """
        Generate explanation using xclingo2.

        Args:
            atom: The atom to explain
            world: The world context
            additional_facts: Additional ASP facts

        Returns:
            Dictionary with explanation results
        """
        full_program = self._render_xclingo_program(atom, world, additional_facts)

        # Write to temp file and run xclingo
        raw_output = ""
        tree_text = ""
        derivation = None

        try:
            with tempfile.NamedTemporaryFile(mode="w", suffix=".lp", delete=False) as f:
                f.write(full_program)
                temp_path = f.name

            # Run xclingo via our runner so we can patch compatibility issues
            # (notably clingo>=5.8 AST comparisons).
            result = subprocess.run(
                [
                    sys.executable,
                    "-m",
                    "mistaber.engine._xclingo_runner",
                    "--auto-tracing=all",
                    "--output=ascii-trees",
                    "-n",
                    "1",
                    "3",  # 1 model, up to 3 explanations
                    "--warn=none",
                    temp_path,
                ],
                capture_output=True,
                text=True,
                timeout=30,
            )

            raw_output = result.stdout + result.stderr
            if result.returncode != 0:
                # Provide the error output in the fallback result for debugging.
                fallback = self._fallback_explanation(atom, world, additional_facts)
                fallback["note"] = (
                    "xclingo failed; falling back to clingo verification. "
                    "See raw_output for details."
                )
                fallback["raw_output"] = raw_output
                return fallback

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
            "raw_output": raw_output,
        }

    def _parse_xclingo_output(self, output: str, atom: str) -> Optional[DerivationNode]:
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
        explanation_lines: list[str] = []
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
            return DerivationNode(atom=atom, label=f"No derivation trace available for {atom}")

        # Parse the tree structure
        return self._parse_tree_lines(explanation_lines, atom)

    def _parse_tree_lines(self, lines: List[str], root_atom: str) -> DerivationNode:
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

            # Calculate depth by counting '|' characters before '|__'
            # xclingo format: "  |  |  |__atom" — each "|  " is one level
            if "|__" in line:
                before_marker = line.split("|__")[0]
                depth = before_marker.count("|") + 1
            else:
                stripped = line.lstrip()
                indent = len(line) - len(stripped)
                depth = max(1, indent // 3)

            # Extract atom and metadata from label if possible
            atom, rule_id, makor = self._parse_label_metadata(label)

            # Create new node
            new_node = DerivationNode(
                atom=atom or label, label=label, rule_id=rule_id, makor=makor, depth=depth
            )

            # Find parent node by backtracking stack to appropriate depth
            while node_stack and node_stack[-1][0] >= depth:
                node_stack.pop()

            if node_stack:
                parent_node = node_stack[-1][1]
                parent_node.children.append(new_node)

            node_stack.append((depth, new_node))

        # Collapse redundant wrapper: if root has exactly one child whose
        # label matches the root, promote that child to avoid duplication.
        if len(root.children) == 1 and root.children[0].label == root.label:
            promoted = root.children[0]
            promoted.depth = 0
            return promoted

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
        match = re.search(r"\|__(\S+)", line)
        if match:
            return match.group(1)

        return ""

    def _parse_label_metadata(self, label: str) -> Tuple[str, str, List[str]]:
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
        rule_match = re.search(r"\b(r_\w+|rule_\w+)\b", label)
        if rule_match:
            rule_id = rule_match.group(1)

        # Try to extract source citations (pattern: sa(X:Y:Z) or makor(...))
        source_pattern = r"(?:sa|makor)\([^)]+\)"
        sources = re.findall(source_pattern, label, re.IGNORECASE)
        if sources:
            makor = sources

        # Try to extract atom if it looks like a predicate
        atom_match = re.match(r"^(\w+\([^)]*\))", label)
        if atom_match:
            atom = atom_match.group(1)

        return atom, rule_id, makor

    def _fallback_explanation(self, atom: str, world: str, additional_facts: str) -> Dict[str, Any]:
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

        # Check if atom holds using clingo
        atom_holds = False
        found_atoms: List[str] = []

        try:
            ctl = clingo.Control(["--warn=none"])
            for path in self._collect_program_files():
                ctl.load(path)

            ctl.add("query_ctx", [], f"query_world({world}).")
            parts: list[tuple[str, list[Any]]] = [("base", []), ("query_ctx", [])]

            if additional_facts.strip():
                ctl.add("scenario", [], additional_facts.strip())
                parts.append(("scenario", []))

            ctl.ground(parts)

            with ctl.solve(yield_=True) as handle:
                for model in handle:
                    all_atoms = [str(a) for a in model.symbols(atoms=True)]
                    found_atoms = all_atoms[:20]
                    if atom in all_atoms:
                        atom_holds = True
                    break
        except Exception as e:
            found_atoms = [f"Error: {e}"]

        # Create a basic derivation node
        derivation = DerivationNode(
            atom=atom, label=f"{atom} (fallback explanation - xclingo not available)", world=world
        )

        return {
            "atom": atom,
            "world": world,
            "using_xclingo": False,
            "atom_holds": atom_holds,
            "derivation": derivation.to_dict(),
            "tree": derivation.to_text(),
            "model_atoms": found_atoms[:20],  # Limit for readability
            "note": "xclingo not available, using basic clingo verification",
        }
