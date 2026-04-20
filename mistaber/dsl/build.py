"""Build pipeline -- compiles all HLL files into the ontology.

Four-phase pipeline:
  Phase 1: Collect & parse .hll files in dependency order
  Phase 2: Merge declarations into base.yaml via BuildManifest + YAMLMerger
  Phase 3: Compile each .hll → .lp using the updated registry
  Phase 4: Regenerate meta.lp from updated base.yaml

Usage:
    python -m mistaber.dsl.build
    python -m mistaber.dsl.build --dsl-root dsl/ --ontology-root mistaber/ontology/
"""

import sys
import tempfile
from dataclasses import dataclass, field
from pathlib import Path
from typing import Dict, List, Optional, Tuple

import yaml

from mistaber.dsl.build_manifest import BuildManifest, BuildManifestError
from mistaber.dsl.compiler.compiler import CompileError, compile_hll, parse_hll
from mistaber.dsl.vocabulary.registry import PredicateRegistry
from mistaber.dsl.yaml_merger import MergeError, YAMLMerger

# Dependency order for HLL layers — each layer may reference sorts/predicates
# declared in earlier layers, so they must be processed first.
LAYER_ORDER = [
    "schema",
    "base",
    "worlds",
    "engine",
    "interpretations",
    "corpus",
]


@dataclass
class BuildResult:
    """Result of a build pipeline run."""

    hll_files: List[Path] = field(default_factory=list)
    lp_files: List[Path] = field(default_factory=list)
    new_sorts: int = 0
    new_predicates: int = 0
    new_enum_values: int = 0
    new_worlds: int = 0
    new_interpretations: int = 0
    warnings: List[str] = field(default_factory=list)
    errors: List[str] = field(default_factory=list)

    @property
    def ok(self) -> bool:
        return len(self.errors) == 0


class BuildPipeline:
    """Compiles all HLL source files into the ontology.

    The pipeline processes .hll files in dependency order (schema → base →
    worlds → engine → interpretations → corpus), merges new declarations
    into base.yaml, compiles HLL to ASP, and regenerates meta.lp.
    """

    # Layers where type checking is skipped during compilation.
    # Type checking is now enabled for all layers — undeclared predicates
    # and arity mismatches produce warnings (not errors) since ASP supports
    # multi-arity predicates and local helper predicates.
    SKIP_TYPE_CHECK_LAYERS: set = set()

    def __init__(
        self,
        dsl_root: Path,
        ontology_root: Path,
        base_yaml_path: Optional[Path] = None,
        meta_lp_path: Optional[Path] = None,
        verbose: bool = True,
        skip_type_check: bool = False,
        project_root: Optional[Path] = None,
    ):
        """Initialize build pipeline.

        Args:
            dsl_root: Root directory containing .hll source files
            ontology_root: Root directory for generated .lp output files
            base_yaml_path: Path to base.yaml (default: dsl_root/../dsl/vocabulary/base.yaml)
            meta_lp_path: Path to output meta.lp (default: ontology_root/meta.lp)
            verbose: Print progress messages to stderr
            skip_type_check: If True, skip type checking for ALL files.
                If False, type checking is still skipped for SKIP_TYPE_CHECK_LAYERS.
            project_root: Root of the repo used to record repo-relative
                source_file paths in base.yaml. Defaults to dsl_root.parent.parent
                (i.e. the directory containing `mistaber/`), which is the repo
                root in the standard layout. Storing paths relative to this root
                keeps base.yaml / meta.lp portable across worktrees and machines.
        """
        self.dsl_root = dsl_root
        self.ontology_root = ontology_root
        self.base_yaml_path = base_yaml_path or (dsl_root / "vocabulary" / "base.yaml")
        self.meta_lp_path = meta_lp_path or (ontology_root / "meta.lp")
        self.verbose = verbose
        self.skip_type_check = skip_type_check
        self.project_root = project_root or dsl_root.parent.parent

    def _hll_source_key(self, hll_path: Path) -> str:
        """Return a repo-relative, POSIX-style key for a .hll path.

        Used as the `source_file` value stored in base.yaml / meta.lp so that
        provenance records are portable and don't leak session / worktree paths.
        Falls back to the absolute path if the file lives outside project_root.
        """
        try:
            rel = hll_path.resolve().relative_to(self.project_root.resolve())
            return rel.as_posix()
        except ValueError:
            return hll_path.as_posix()

    def _log(self, msg: str) -> None:
        if self.verbose:
            print(msg, file=sys.stderr)

    def _collect_hll_files(self) -> List[Path]:
        """Collect .hll files in dependency order across layers."""
        files: List[Path] = []
        for layer in LAYER_ORDER:
            layer_dir = self.dsl_root / layer
            if not layer_dir.exists():
                continue
            # Within each layer, sort alphabetically for deterministic ordering
            layer_files = sorted(layer_dir.rglob("*.hll"))
            files.extend(layer_files)
        return files

    def _collect_lp_passthrough_files(self) -> List[Tuple[Path, Path]]:
        """Collect .lp files in dsl/ that should be copied verbatim to ontology/.

        These are files that contain syntax not expressible in HLL (e.g. asprin
        directives) but must live in dsl/ as source-of-truth.

        Returns:
            List of (source_path, dest_path) tuples
        """
        passthroughs: List[Tuple[Path, Path]] = []
        for layer in LAYER_ORDER:
            layer_dir = self.dsl_root / layer
            if not layer_dir.exists():
                continue
            for lp_file in sorted(layer_dir.rglob("*.lp")):
                relative = lp_file.relative_to(self.dsl_root)
                dest = self.ontology_root / relative
                passthroughs.append((lp_file, dest))
        return passthroughs

    def _should_skip_type_check(self, hll_path: Path) -> bool:
        """Check if a file is in a layer that skips type checking."""
        try:
            relative = hll_path.relative_to(self.dsl_root)
            layer = relative.parts[0] if relative.parts else ""
            return layer in self.SKIP_TYPE_CHECK_LAYERS
        except ValueError:
            return False

    def _hll_to_lp_path(self, hll_path: Path) -> Path:
        """Map an HLL source path to its corresponding ontology .lp path.

        dsl/{layer}/{name}.hll → ontology/{layer}/{name}.lp
        Preserves subdirectory structure (e.g. corpus/yd_87/base.hll).
        """
        relative = hll_path.relative_to(self.dsl_root)
        return self.ontology_root / relative.with_suffix(".lp")

    def run(self) -> BuildResult:
        """Execute the full build pipeline.

        The build is all-or-nothing: base.yaml and .lp files are only
        written after all phases succeed. If any phase fails, no files
        are modified.

        Returns:
            BuildResult with collected stats and any errors/warnings
        """
        result = BuildResult()

        # Phase 1: Collect & Parse
        self._log("[1/4] Collecting .hll files...")
        hll_files = self._collect_hll_files()
        result.hll_files = hll_files

        if not hll_files:
            self._log("[1/4] No .hll files found -- nothing to build.")
            self._log("Build complete (no-op).")
            return result

        # Collect .lp passthrough files (asprin, etc.)
        lp_passthroughs = self._collect_lp_passthrough_files()

        # Check for naming conflicts: foo.hll and foo.lp in same directory
        hll_stems = {f.relative_to(self.dsl_root).with_suffix("") for f in hll_files}
        for src, _ in lp_passthroughs:
            stem = src.relative_to(self.dsl_root).with_suffix("")
            if stem in hll_stems:
                result.errors.append(
                    f"Naming conflict: both {stem}.hll and {stem}.lp exist in dsl/"
                )
                return result

        pt_msg = f" + {len(lp_passthroughs)} .lp passthrough(s)" if lp_passthroughs else ""
        self._log(f"[1/4] Found {len(hll_files)} .hll files{pt_msg}")

        manifest = BuildManifest()
        parsed_sources: Dict[Path, str] = {}

        for hll_path in hll_files:
            try:
                source = hll_path.read_text(encoding="utf-8")
                parsed_sources[hll_path] = source
                ast = parse_hll(source)
                manifest.add_from_parse_result(ast, self._hll_source_key(hll_path))
            except (CompileError, BuildManifestError) as e:
                result.errors.append(f"{hll_path}: {e}")
            except Exception as e:
                result.errors.append(f"{hll_path}: unexpected error: {e}")

        if result.errors:
            self._log(f"[1/4] FAILED -- {len(result.errors)} error(s) during collection")
            for err in result.errors:
                self._log(f"  ERROR: {err}")
            return result

        # Count what's new
        result.new_sorts = len(manifest.sorts)
        result.new_predicates = len(manifest.predicates)
        result.new_enum_values = sum(len(e.values) for e in manifest.enums.values())
        result.new_worlds = len(manifest.worlds)
        result.new_interpretations = len(manifest.interprets)

        # Phase 2: Registry Update (merge to temp -- don't touch real base.yaml yet)
        self._log(
            f"[2/4] Registry: {result.new_sorts} sorts, "
            f"{result.new_predicates} predicates, "
            f"{result.new_enum_values} enum values, "
            f"{result.new_worlds} worlds, "
            f"{result.new_interpretations} interpretations"
        )

        try:
            merger = YAMLMerger(self.base_yaml_path)
            merged_data = merger.merge(manifest)
        except MergeError as e:
            result.errors.append(f"Registry merge failed: {e}")
            self._log(f"[2/4] FAILED -- {e}")
            return result

        # Write merged data to a temp file and validate + load registry from it
        try:
            updated_registry, merged_yaml_data = self._validate_merged_registry(merged_data)
        except Exception as e:
            result.errors.append(f"Registry validation failed: {e}")
            self._log(f"[2/4] FAILED -- {e}")
            return result

        # Phase 3: Compile HLL -> ASP (to memory, not disk)
        self._log(f"[3/4] Compiling {len(hll_files)} .hll -> .lp files...")

        compiled_files: List[Tuple[Path, str]] = []  # (lp_path, asp_content)

        for hll_path in hll_files:
            source = parsed_sources[hll_path]
            lp_path = self._hll_to_lp_path(hll_path)

            # Determine whether to skip type checking for this file
            skip_tc = self.skip_type_check or self._should_skip_type_check(hll_path)

            try:
                asp, file_warnings = compile_hll(
                    source,
                    return_warnings=True,
                    registry=updated_registry,
                    skip_type_check=skip_tc,
                )
                for w in file_warnings:
                    result.warnings.append(f"{hll_path}: {w.message}")

                compiled_files.append((lp_path, asp))

            except CompileError as e:
                result.errors.append(f"{hll_path}: {e}")
            except Exception as e:
                result.errors.append(f"{hll_path}: unexpected compile error: {e}")

        if result.errors:
            self._log(f"[3/4] FAILED -- {len(result.errors)} error(s) during compilation")
            for err in result.errors:
                self._log(f"  ERROR: {err}")
            return result

        self._log(f"[3/4] Compiled {len(compiled_files)} files")

        # Phase 4: Generate Meta + Provenance (to memory)
        self._log("[4/4] Generating meta.lp...")
        try:
            from mistaber.viz.generate_meta import generate_meta_lp

            meta_content = generate_meta_lp(merged_yaml_data)
        except Exception as e:
            result.errors.append(f"meta.lp generation failed: {e}")
            self._log(f"[4/4] FAILED -- {e}")
            return result

        # ── All phases succeeded -- commit all outputs to disk ──────────
        self._commit_outputs(merged_data, compiled_files, meta_content, result, lp_passthroughs)

        # Summary
        self._log(f"[4/4] Generated {self.meta_lp_path}")
        self._log("Build complete.")

        if result.warnings:
            self._log(f"  {len(result.warnings)} warning(s)")
            for warning_msg in result.warnings:
                self._log(f"  WARNING: {warning_msg}")

        return result

    def _validate_merged_registry(self, merged_data: Dict) -> Tuple[PredicateRegistry, Dict]:
        """Write merged data to temp, validate, and load registry.

        Returns:
            (registry, merged_data) -- the validated registry and the data dict

        Raises:
            ValueError: If the merged data fails registry validation
        """
        with tempfile.NamedTemporaryFile(
            mode="w", suffix=".yaml", delete=False, encoding="utf-8"
        ) as f:
            yaml.dump(
                merged_data,
                f,
                default_flow_style=False,
                allow_unicode=True,
                sort_keys=False,
            )
            temp_path = Path(f.name)

        try:
            registry = PredicateRegistry.load(temp_path)
            return registry, merged_data
        finally:
            temp_path.unlink(missing_ok=True)

    def _commit_outputs(
        self,
        merged_data: Dict,
        compiled_files: List[Tuple[Path, str]],
        meta_content: str,
        result: BuildResult,
        lp_passthroughs: Optional[List[Tuple[Path, Path]]] = None,
    ) -> None:
        """Write all outputs to disk after all phases succeed."""
        # Write base.yaml atomically
        temp_yaml = self.base_yaml_path.with_suffix(".yaml.tmp")
        with open(temp_yaml, "w", encoding="utf-8") as f:
            yaml.dump(
                merged_data,
                f,
                default_flow_style=False,
                allow_unicode=True,
                sort_keys=False,
            )
        temp_yaml.rename(self.base_yaml_path)

        # Write compiled .lp files
        for lp_path, asp_content in compiled_files:
            lp_path.parent.mkdir(parents=True, exist_ok=True)
            relative_lp = lp_path.relative_to(self.ontology_root)
            source_hll = f"dsl/{relative_lp.with_suffix('.hll')}"
            header = (
                f"% AUTO-GENERATED by mistaber's HLL compiler -- DO NOT EDIT\n"
                f"% Source: {source_hll}\n"
                f"% Regenerate: python -m mistaber.dsl.build\n\n"
            )
            lp_path.write_text(header + asp_content, encoding="utf-8")
            result.lp_files.append(lp_path)

        # Copy .lp passthrough files verbatim
        import shutil

        for src, dest in lp_passthroughs or []:
            dest.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(src, dest)
            result.lp_files.append(dest)

        # Write meta.lp
        self.meta_lp_path.parent.mkdir(parents=True, exist_ok=True)
        meta_header = (
            "% AUTO-GENERATED by mistaber's build pipeline -- DO NOT EDIT\n"
            "% Source: dsl/vocabulary/base.yaml\n"
            "% Regenerate: python -m mistaber.dsl.build\n\n"
        )
        self.meta_lp_path.write_text(meta_header + meta_content, encoding="utf-8")


def main(args: Optional[List[str]] = None) -> int:
    """CLI entry point for the build pipeline.

    Args:
        args: Command line arguments. If None, uses sys.argv[1:].

    Returns:
        Exit code (0 = success, 1 = errors)
    """
    import argparse

    parser = argparse.ArgumentParser(
        prog="mistaber.dsl.build",
        description="Build pipeline: compile HLL sources into the ontology",
    )
    parser.add_argument(
        "--dsl-root",
        type=Path,
        default=None,
        help="Root directory for .hll sources (default: auto-detect from project root)",
    )
    parser.add_argument(
        "--ontology-root",
        type=Path,
        default=None,
        help="Root directory for .lp output (default: auto-detect from project root)",
    )
    parser.add_argument("--quiet", "-q", action="store_true", help="Suppress progress messages")
    parser.add_argument(
        "--skip-type-check",
        action="store_true",
        help="Skip type checking for all files (default: only skip for schema/base/worlds layers)",
    )

    parsed = parser.parse_args(args)

    # Auto-detect project root
    project_root = _find_project_root()

    dsl_root = parsed.dsl_root or (project_root / "mistaber" / "dsl")
    ontology_root = parsed.ontology_root or (project_root / "mistaber" / "ontology")

    if not dsl_root.exists():
        print(f"Error: DSL root not found: {dsl_root}", file=sys.stderr)
        return 1

    pipeline = BuildPipeline(
        dsl_root=dsl_root,
        ontology_root=ontology_root,
        verbose=not parsed.quiet,
        skip_type_check=parsed.skip_type_check,
    )

    result = pipeline.run()

    if not result.ok:
        return 1
    return 0


def _find_project_root() -> Path:
    """Find the project root by looking for pyproject.toml or .git."""
    current = Path.cwd()
    for parent in [current, *current.parents]:
        if (parent / "pyproject.toml").exists() or (parent / ".git").exists():
            return parent
    return current


if __name__ == "__main__":
    sys.exit(main())
