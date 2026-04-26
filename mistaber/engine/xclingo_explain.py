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
    inherited_from: str = ""
    madrega: str = ""
    makor: List[str] = field(default_factory=list)
    immediate_rule: str = ""
    source_rule: str = ""
    metadata_matches: List[Dict[str, str]] = field(default_factory=list)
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
            "inherited_from": self.inherited_from,
            "madrega": self.madrega,
            "makor": self.makor,
            "immediate_rule": self.immediate_rule,
            "source_rule": self.source_rule,
            "metadata_matches": self.metadata_matches,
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
        if self.world:
            lines.append(f"{child_prefix}    World: {self.world}")
        if self.inherited_from:
            lines.append(f"{child_prefix}    Inherited from: {self.inherited_from}")
        if self.madrega:
            lines.append(f"{child_prefix}    Madrega: {self.madrega}")
        if self.immediate_rule:
            lines.append(f"{child_prefix}    Immediate rule: {self.immediate_rule}")
        if self.source_rule:
            lines.append(f"{child_prefix}    Source rule: {self.source_rule}")
        if self.rule_id and not (self.immediate_rule or self.source_rule):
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
        metadata_source = "none"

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
                    "--print-models",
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
            metadata_atoms = self._metadata_atoms_from_xclingo_output(raw_output)
            metadata_index = self._build_metadata_index(metadata_atoms)
            if metadata_atoms:
                metadata_source = "xclingo_output"
            if derivation:
                self._enrich_derivation_tree(derivation, metadata_index)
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
            "metadata_source": metadata_source,
        }

    @staticmethod
    def _split_top_level_args(arg_text: str) -> List[str]:
        """Split a comma-separated ASP argument list without splitting nested terms."""
        args: List[str] = []
        current: List[str] = []
        depth = 0
        in_string = False
        escape = False

        for char in arg_text:
            if in_string:
                current.append(char)
                if escape:
                    escape = False
                elif char == "\\":
                    escape = True
                elif char == '"':
                    in_string = False
                continue

            if char == '"':
                in_string = True
                current.append(char)
                continue
            if char == "(":
                depth += 1
            elif char == ")":
                depth = max(0, depth - 1)
            elif char == "," and depth == 0:
                args.append("".join(current).strip())
                current = []
                continue
            current.append(char)

        if current or arg_text.strip():
            args.append("".join(current).strip())
        return args

    @classmethod
    def _parse_atom(cls, atom: str) -> Tuple[str, List[str]]:
        """Parse a ground atom into predicate and top-level arguments."""
        atom = atom.strip()
        match = re.match(r"^([a-z][A-Za-z0-9_]*)\((.*)\)$", atom)
        if not match:
            return atom, []
        return match.group(1), cls._split_top_level_args(match.group(2))

    @classmethod
    def _metadata_atoms_from_xclingo_output(cls, output: str) -> List[str]:
        """Extract relevant metadata atoms from xclingo's printed answer set only."""
        model_chunks: List[str] = []
        in_answer = False
        for line in output.splitlines():
            stripped = line.strip()
            if stripped.startswith("Answer:"):
                in_answer = True
                continue
            if not in_answer:
                continue
            if (
                stripped.startswith("##Explanation:")
                or stripped.startswith("##Total")
                or stripped.startswith("Models:")
            ):
                break
            # xclingo may interleave diagnostics after Answer. They are not model atoms.
            if (
                not stripped
                or stripped.startswith("<")
                or stripped.startswith("info:")
                or stripped.startswith("warning:")
                or stripped.startswith("error:")
            ):
                continue
            model_chunks.append(stripped)
        return cls._metadata_atoms_from_text(" ".join(model_chunks))

    @classmethod
    def _metadata_atoms_from_text(cls, text: str) -> List[str]:
        """Extract relevant metadata atoms from known model text."""
        prefixes = (
            "rule(",
            "makor(",
            "madrega(",
            "scope(",
            "asserts_rule(",
            "endorses_rule(",
            "holds_via_rule(",
        )
        atoms: List[str] = []
        for match in re.finditer(
            r"\b(?:rule|makor|madrega|scope|asserts_rule|endorses_rule|holds_via_rule)\(",
            text,
        ):
            atom = cls._read_balanced_atom(text, match.start())
            if atom and atom.startswith(prefixes):
                atoms.append(atom)
        return sorted(set(atoms))

    @staticmethod
    def _read_balanced_atom(text: str, start: int) -> str:
        """Read one balanced function-style atom from text starting at predicate."""
        depth = 0
        in_string = False
        escape = False
        saw_open = False
        for idx in range(start, len(text)):
            char = text[idx]
            if in_string:
                if escape:
                    escape = False
                elif char == "\\":
                    escape = True
                elif char == '"':
                    in_string = False
                continue
            if char == '"':
                in_string = True
                continue
            if char == "(":
                depth += 1
                saw_open = True
            elif char == ")":
                depth -= 1
                if saw_open and depth == 0:
                    return text[start : idx + 1]
        return ""

    @classmethod
    def _build_metadata_index(cls, atoms: List[str]) -> Dict[str, Any]:
        """Build deterministic indexes for M12 provenance and rule metadata atoms."""
        index: Dict[str, Any] = {
            "makor": {},
            "madrega": {},
            "scope": {},
            "asserts_rule": {},
            "endorses_rule": {},
            "holds_via_rule": {},
        }

        for atom in sorted(set(atoms)):
            pred, args = cls._parse_atom(atom)
            if pred == "makor" and len(args) == 2:
                index["makor"].setdefault(args[0], []).append(args[1])
            elif pred == "madrega" and len(args) == 2:
                index["madrega"][args[0]] = args[1]
            elif pred == "scope" and len(args) == 2:
                index["scope"][args[0]] = args[1]
            elif pred in {"asserts_rule", "endorses_rule"} and len(args) == 3:
                key = (args[0], args[1])
                index[pred].setdefault(key, []).append(args[2])
            elif pred == "holds_via_rule" and len(args) == 5:
                origin, prop, world, immediate, source = args
                match = {
                    "origin": origin,
                    "prop": prop,
                    "world": world,
                    "immediate_rule": immediate,
                    "source_rule": source,
                }
                index[pred].setdefault((prop, world), []).append(match)

        for sources in index["makor"].values():
            sources.sort()
        for pred in ("asserts_rule", "endorses_rule", "holds_via_rule"):
            for matches in index[pred].values():
                matches.sort(key=lambda value: str(value))
        return index

    def _enrich_derivation_tree(self, node: DerivationNode, metadata_index: Dict[str, Any]) -> None:
        """Attach rule/source/world metadata to parsed xclingo derivation nodes."""
        match = self._select_metadata_match(node, metadata_index)
        if match:
            self._apply_metadata_match(node, match, metadata_index)
        for child in node.children:
            self._enrich_derivation_tree(child, metadata_index)

    def _select_metadata_match(
        self, node: DerivationNode, metadata_index: Dict[str, Any]
    ) -> Optional[Dict[str, str]]:
        pred, args = self._parse_atom(node.atom)
        if pred in {"asserts", "endorses"} and len(args) == 2:
            rules = metadata_index[f"{pred}_rule"].get((args[0], args[1]), [])
            if len(rules) != 1:
                return None
            rule = rules[0]
            return {
                "origin": pred[:-1] + "ed" if pred == "asserts" else "endorsed",
                "prop": args[1],
                "world": args[0],
                "immediate_rule": rule,
                "source_rule": rule,
            }

        if pred in {"asserts_rule", "endorses_rule"} and len(args) == 3:
            return {
                "origin": pred.removesuffix("_rule")[:-1] + "ed"
                if pred == "asserts_rule"
                else "endorsed",
                "prop": args[1],
                "world": args[0],
                "immediate_rule": args[2],
                "source_rule": args[2],
            }

        if pred == "holds_via_rule" and len(args) == 5:
            return {
                "origin": args[0],
                "prop": args[1],
                "world": args[2],
                "immediate_rule": args[3],
                "source_rule": args[4],
            }

        if pred == "holds_via" and len(args) == 3:
            origin, prop, world = args
            matches = metadata_index["holds_via_rule"].get((prop, world), [])
            exact = [m for m in matches if m["origin"] == origin]
            return exact[0] if len(exact) == 1 else None

        if pred == "holds" and len(args) == 2:
            prop, world = args
            child_match = self._select_holds_child_match(node, prop, world, metadata_index)
            if child_match:
                return child_match
            matches = metadata_index["holds_via_rule"].get((prop, world), [])
            return matches[0] if len(matches) == 1 else None

        return None

    def _select_holds_child_match(
        self,
        node: DerivationNode,
        prop: str,
        world: str,
        metadata_index: Dict[str, Any],
    ) -> Optional[Dict[str, str]]:
        """Use the xclingo-selected holds_via child to choose matching metadata."""
        matches = metadata_index["holds_via_rule"].get((prop, world), [])
        for child in node.children:
            child_pred, child_args = self._parse_atom(child.atom)
            if child_pred != "holds_via" or len(child_args) != 3:
                continue
            origin, child_prop, child_world = child_args
            if child_prop != prop or child_world != world:
                continue
            exact = [m for m in matches if m["origin"] == origin]
            if len(exact) == 1:
                return dict(exact[0])
        return None

    def _apply_metadata_match(
        self,
        node: DerivationNode,
        match: Dict[str, str],
        metadata_index: Dict[str, Any],
    ) -> None:
        immediate_rule = match["immediate_rule"]
        source_rule = match["source_rule"]
        node.world = match["world"]
        node.immediate_rule = immediate_rule
        node.source_rule = source_rule
        node.rule_id = immediate_rule
        node.metadata_matches = [
            {
                "origin": m["origin"],
                "immediate_rule": m["immediate_rule"],
                "source_rule": m["source_rule"],
            }
            for m in metadata_index["holds_via_rule"].get((match["prop"], match["world"]), [])
        ]

        inherited_from = self._inherited_parent(match["origin"])
        if inherited_from:
            node.inherited_from = inherited_from

        metadata_rule = source_rule or immediate_rule
        node.madrega = metadata_index["madrega"].get(metadata_rule, "") or metadata_index[
            "madrega"
        ].get(immediate_rule, "")
        sources = metadata_index["makor"].get(metadata_rule, []) or metadata_index["makor"].get(
            immediate_rule, []
        )
        node.makor = list(sources)

    @staticmethod
    def _inherited_parent(origin: str) -> str:
        match = re.match(r"^inherited\((.*)\)$", origin)
        return match.group(1) if match else ""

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

            # Extract only the atom shape from the label. Provenance metadata
            # must come from answer-set atoms, not from trace-label text.
            atom = self._parse_label_atom(label)

            # Create new node
            new_node = DerivationNode(atom=atom or label, label=label, depth=depth)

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
        marker = "|__"
        marker_index = line.find(marker)
        if marker_index == -1:
            return ""

        content = line[marker_index + len(marker) :].lstrip()
        if content.startswith('"'):
            chars: List[str] = []
            escape = False
            for char in content[1:]:
                if escape:
                    chars.append(char)
                    escape = False
                    continue
                if char == "\\":
                    escape = True
                    continue
                if char == '"':
                    return "".join(chars)
                chars.append(char)
            return "".join(chars)

        # Also try without quotes for auto-traced atoms
        match = re.match(r"(\S+)", content)
        if match:
            return match.group(1)

        return ""

    def _parse_label_atom(self, label: str) -> str:
        """Extract the atom from a trace label without trusting label metadata."""
        atom = label
        atom_match = re.match(r"^\w+\(", label)
        if atom_match:
            atom = self._read_balanced_atom(label, 0) or atom
        return atom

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
