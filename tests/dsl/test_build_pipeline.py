"""Tests for the build pipeline (mistaber.dsl.build).

Tests the 4-phase pipeline: collect → registry update → compile → generate meta.
Uses temporary directories with .hll files to simulate a project structure.
"""

import shutil
import textwrap
from pathlib import Path

import pytest
import yaml

from mistaber.dsl.build import LAYER_ORDER, BuildPipeline, BuildResult, main

# Path to real base.yaml for integration tests
PROJECT_ROOT = Path(__file__).parent.parent.parent
REAL_BASE_YAML = PROJECT_ROOT / "mistaber" / "dsl" / "vocabulary" / "base.yaml"


@pytest.fixture
def build_env(tmp_path):
    """Set up a temporary build environment with dsl/ and ontology/ dirs.

    Copies the real base.yaml so the pipeline has a valid registry to work with.
    """
    dsl_root = tmp_path / "dsl"
    ontology_root = tmp_path / "ontology"
    vocab_dir = dsl_root / "vocabulary"
    vocab_dir.mkdir(parents=True)
    ontology_root.mkdir(parents=True)

    # Copy real base.yaml
    shutil.copy2(REAL_BASE_YAML, vocab_dir / "base.yaml")

    return {
        "tmp_path": tmp_path,
        "dsl_root": dsl_root,
        "ontology_root": ontology_root,
        "base_yaml": vocab_dir / "base.yaml",
    }


def write_hll(dsl_root: Path, layer: str, name: str, content: str) -> Path:
    """Helper: write an .hll file under dsl_root/{layer}/{name}.hll."""
    layer_dir = dsl_root / layer
    layer_dir.mkdir(parents=True, exist_ok=True)
    hll_path = layer_dir / name
    hll_path.write_text(textwrap.dedent(content), encoding="utf-8")
    return hll_path


# Valid minimal HLL snippet (uses correct grammar syntax)
MINIMAL_HLL = "@world(base)\nis_food(chicken).\n"


class TestBuildPipelineCollection:
    """Phase 1: Collect .hll files in dependency order."""

    def test_no_hll_files(self, build_env):
        """Empty dsl directory produces a no-op build."""
        pipeline = BuildPipeline(
            dsl_root=build_env["dsl_root"],
            ontology_root=build_env["ontology_root"],
            verbose=False,
        )
        result = pipeline.run()
        assert result.ok
        assert len(result.hll_files) == 0
        assert len(result.lp_files) == 0

    def test_layer_ordering(self, build_env):
        """Files are collected in layer dependency order."""
        dsl = build_env["dsl_root"]

        # Create files in reverse order -- pipeline should still order them correctly
        write_hll(dsl, "corpus", "test.hll", MINIMAL_HLL)
        write_hll(dsl, "schema", "sorts.hll", MINIMAL_HLL)
        write_hll(dsl, "worlds", "w.hll", MINIMAL_HLL)

        pipeline = BuildPipeline(
            dsl_root=dsl,
            ontology_root=build_env["ontology_root"],
            verbose=False,
        )
        files = pipeline._collect_hll_files()

        # schema should come before worlds, worlds before corpus
        file_layers = []
        for f in files:
            rel = f.relative_to(dsl)
            file_layers.append(rel.parts[0])

        assert file_layers.index("schema") < file_layers.index("worlds")
        assert file_layers.index("worlds") < file_layers.index("corpus")

    def test_missing_layers_skipped(self, build_env):
        """Layers without directories are silently skipped."""
        dsl = build_env["dsl_root"]
        write_hll(dsl, "schema", "test.hll", MINIMAL_HLL)

        pipeline = BuildPipeline(
            dsl_root=dsl,
            ontology_root=build_env["ontology_root"],
            verbose=False,
        )
        files = pipeline._collect_hll_files()
        assert len(files) == 1
        assert files[0].name == "test.hll"

    def test_corpus_subdirectories(self, build_env):
        """Corpus layer collects from subdirectories recursively."""
        dsl = build_env["dsl_root"]
        write_hll(dsl, "corpus/yd_87", "base.hll", MINIMAL_HLL)
        write_hll(dsl, "corpus/yd_89", "base.hll", MINIMAL_HLL)

        pipeline = BuildPipeline(
            dsl_root=dsl,
            ontology_root=build_env["ontology_root"],
            verbose=False,
        )
        files = pipeline._collect_hll_files()
        assert len(files) == 2

    def test_alphabetical_within_layer(self, build_env):
        """Within each layer, files are sorted alphabetically."""
        dsl = build_env["dsl_root"]
        write_hll(dsl, "base", "zebra.hll", MINIMAL_HLL)
        write_hll(dsl, "base", "alpha.hll", MINIMAL_HLL)
        write_hll(dsl, "base", "mid.hll", MINIMAL_HLL)

        pipeline = BuildPipeline(
            dsl_root=dsl,
            ontology_root=build_env["ontology_root"],
            verbose=False,
        )
        files = pipeline._collect_hll_files()
        names = [f.name for f in files]
        assert names == ["alpha.hll", "mid.hll", "zebra.hll"]


class TestBuildPipelinePathMapping:
    """HLL to LP path mapping."""

    def test_simple_path_mapping(self, build_env):
        pipeline = BuildPipeline(
            dsl_root=build_env["dsl_root"],
            ontology_root=build_env["ontology_root"],
            verbose=False,
        )
        hll = build_env["dsl_root"] / "schema" / "sorts.hll"
        lp = pipeline._hll_to_lp_path(hll)
        assert lp == build_env["ontology_root"] / "schema" / "sorts.lp"

    def test_nested_path_mapping(self, build_env):
        pipeline = BuildPipeline(
            dsl_root=build_env["dsl_root"],
            ontology_root=build_env["ontology_root"],
            verbose=False,
        )
        hll = build_env["dsl_root"] / "corpus" / "yd_87" / "base.hll"
        lp = pipeline._hll_to_lp_path(hll)
        assert lp == build_env["ontology_root"] / "corpus" / "yd_87" / "base.lp"


class TestBuildPipelineEndToEnd:
    """Full pipeline integration tests."""

    def test_simple_hll_compiles(self, build_env):
        """A minimal HLL file compiles and produces an .lp file."""
        dsl = build_env["dsl_root"]

        write_hll(
            dsl,
            "base",
            "simple.hll",
            """\
            @world(base)
            is_food(chicken).
            food_cat(chicken, basar).
            """,
        )

        pipeline = BuildPipeline(
            dsl_root=dsl,
            ontology_root=build_env["ontology_root"],
            verbose=False,
        )
        result = pipeline.run()

        assert result.ok, f"Build failed: {result.errors}"
        assert len(result.lp_files) == 1
        lp_path = build_env["ontology_root"] / "base" / "simple.lp"
        assert lp_path.exists()
        content = lp_path.read_text()
        assert "is_food(chicken)" in content
        assert "food_cat(chicken" in content and "basar)" in content

    def test_declare_adds_to_registry(self, build_env):
        """@declare directives get merged into base.yaml."""
        dsl = build_env["dsl_root"]

        write_hll(
            dsl,
            "schema",
            "new_pred.hll",
            """\
            @world(base)
            @declare(test_build_pred, [food, food], hebrew="בדיקת בניה", english="build test predicate", cwa=true)
            test_build_pred(chicken, milk).
            """,
        )

        pipeline = BuildPipeline(
            dsl_root=dsl,
            ontology_root=build_env["ontology_root"],
            verbose=False,
        )
        result = pipeline.run()

        assert result.ok, f"Build failed: {result.errors}"
        assert result.new_predicates >= 1

        # Verify base.yaml was updated
        with open(build_env["base_yaml"], encoding="utf-8") as f:
            data = yaml.safe_load(f)
        pred_names = [p["name"] for p in data["predicates"]]
        assert "test_build_pred" in pred_names

    def test_parse_error_fails_build(self, build_env):
        """Invalid HLL syntax produces a build error."""
        dsl = build_env["dsl_root"]
        write_hll(dsl, "base", "bad.hll", "this is !!! not valid HLL @#$%\n")

        pipeline = BuildPipeline(
            dsl_root=dsl,
            ontology_root=build_env["ontology_root"],
            verbose=False,
        )
        result = pipeline.run()

        assert not result.ok
        assert any("bad.hll" in err for err in result.errors)

    def test_manifest_conflict_fails_build(self, build_env):
        """Conflicting declarations across files produce a build error."""
        dsl = build_env["dsl_root"]

        write_hll(
            dsl,
            "schema",
            "pred_a.hll",
            """\
            @world(base)
            @declare(conflicting_pred, [food], hebrew="a", english="conflict a")
            """,
        )
        write_hll(
            dsl,
            "base",
            "pred_b.hll",
            """\
            @world(base)
            @declare(conflicting_pred, [food, food], hebrew="b", english="conflict b")
            """,
        )

        pipeline = BuildPipeline(
            dsl_root=dsl,
            ontology_root=build_env["ontology_root"],
            verbose=False,
        )
        result = pipeline.run()

        assert not result.ok
        assert any("conflicting_pred" in err for err in result.errors)

    def test_multiple_layers_compile(self, build_env):
        """Files from different layers all compile and produce .lp output."""
        dsl = build_env["dsl_root"]

        write_hll(
            dsl,
            "schema",
            "test_sorts.hll",
            """\
            @world(base)
            is_food(chicken).
            """,
        )
        write_hll(
            dsl,
            "base",
            "test_facts.hll",
            """\
            @world(base)
            food_cat(chicken, basar).
            """,
        )

        pipeline = BuildPipeline(
            dsl_root=dsl,
            ontology_root=build_env["ontology_root"],
            verbose=False,
        )
        result = pipeline.run()

        assert result.ok, f"Build failed: {result.errors}"
        assert len(result.lp_files) == 2
        assert (build_env["ontology_root"] / "schema" / "test_sorts.lp").exists()
        assert (build_env["ontology_root"] / "base" / "test_facts.lp").exists()

    def test_meta_lp_regenerated(self, build_env):
        """Phase 4 regenerates meta.lp."""
        dsl = build_env["dsl_root"]
        meta_path = build_env["ontology_root"] / "meta.lp"

        write_hll(
            dsl,
            "base",
            "simple.hll",
            """\
            @world(base)
            is_food(chicken).
            """,
        )

        pipeline = BuildPipeline(
            dsl_root=dsl,
            ontology_root=build_env["ontology_root"],
            verbose=False,
        )
        result = pipeline.run()

        assert result.ok, f"Build failed: {result.errors}"
        assert meta_path.exists()
        content = meta_path.read_text()
        assert "Auto-generated from base.yaml" in content
        assert "predicate_def(" in content

    def test_idempotent_build(self, build_env):
        """Running the pipeline twice produces the same result."""
        dsl = build_env["dsl_root"]

        write_hll(
            dsl,
            "base",
            "idem.hll",
            """\
            @world(base)
            is_food(chicken).
            """,
        )

        pipeline = BuildPipeline(
            dsl_root=dsl,
            ontology_root=build_env["ontology_root"],
            verbose=False,
        )

        result1 = pipeline.run()
        assert result1.ok, f"Build 1 failed: {result1.errors}"

        # Run again -- should still succeed (idempotent)
        pipeline2 = BuildPipeline(
            dsl_root=dsl,
            ontology_root=build_env["ontology_root"],
            verbose=False,
        )
        result2 = pipeline2.run()
        assert result2.ok, f"Build 2 failed: {result2.errors}"
        assert len(result2.lp_files) == len(result1.lp_files)

    def test_sort_declaration_with_predicate(self, build_env):
        """@sort and @declare together create a valid, compilable HLL file."""
        dsl = build_env["dsl_root"]

        write_hll(
            dsl,
            "schema",
            "new_sort.hll",
            """\
            @world(base)
            @sort(build_test_sort, normative, "a test sort for the build pipeline")
            @declare(build_test_pred, [build_test_sort], hebrew="בדיקה", english="build test")
            build_test_pred(test_item).
            """,
        )

        pipeline = BuildPipeline(
            dsl_root=dsl,
            ontology_root=build_env["ontology_root"],
            verbose=False,
        )
        result = pipeline.run()

        assert result.ok, f"Build failed: {result.errors}"
        assert result.new_sorts >= 1
        assert result.new_predicates >= 1

        # Verify registry has the new sort
        with open(build_env["base_yaml"], encoding="utf-8") as f:
            data = yaml.safe_load(f)
        sort_names = []
        for s in data["sorts"]:
            if isinstance(s, str):
                sort_names.append(s)
            else:
                sort_names.append(s["name"])
        assert "build_test_sort" in sort_names

    def test_corpus_nested_output(self, build_env):
        """Corpus files in subdirectories produce correctly nested .lp output."""
        dsl = build_env["dsl_root"]

        write_hll(
            dsl,
            "corpus/yd_87",
            "seif_3.hll",
            """\
            @world(base)
            is_food(chicken).
            """,
        )

        pipeline = BuildPipeline(
            dsl_root=dsl,
            ontology_root=build_env["ontology_root"],
            verbose=False,
        )
        result = pipeline.run()

        assert result.ok, f"Build failed: {result.errors}"
        expected_lp = build_env["ontology_root"] / "corpus" / "yd_87" / "seif_3.lp"
        assert expected_lp.exists()


class TestBuildPipelineCLI:
    """Test the CLI entry point (main function)."""

    def test_cli_with_no_hll(self, build_env, monkeypatch):
        """CLI returns 0 when there are no .hll files."""
        monkeypatch.chdir(build_env["tmp_path"])

        # Create a minimal project structure so _find_project_root works
        (build_env["tmp_path"] / ".git").mkdir()

        exit_code = main(
            [
                "--dsl-root",
                str(build_env["dsl_root"]),
                "--ontology-root",
                str(build_env["ontology_root"]),
                "--quiet",
            ]
        )
        assert exit_code == 0

    def test_cli_nonexistent_dsl_root(self, tmp_path, monkeypatch):
        """CLI returns 1 for nonexistent dsl root."""
        monkeypatch.chdir(tmp_path)
        (tmp_path / ".git").mkdir()

        exit_code = main(
            [
                "--dsl-root",
                str(tmp_path / "nonexistent"),
                "--ontology-root",
                str(tmp_path / "ontology"),
                "--quiet",
            ]
        )
        assert exit_code == 1


class TestBuildResult:
    """Test BuildResult dataclass."""

    def test_ok_with_no_errors(self):
        result = BuildResult()
        assert result.ok

    def test_not_ok_with_errors(self):
        result = BuildResult(errors=["something failed"])
        assert not result.ok

    def test_ok_with_warnings(self):
        result = BuildResult(warnings=["minor issue"])
        assert result.ok


class TestBuildPipelineAtomicity:
    """Build is all-or-nothing -- failed phases must not mutate disk."""

    def test_parse_failure_preserves_base_yaml(self, build_env):
        """If Phase 1 parsing fails, base.yaml is unchanged."""
        dsl = build_env["dsl_root"]
        original_yaml = build_env["base_yaml"].read_text(encoding="utf-8")

        # One valid file and one invalid -- Phase 1 should fail
        write_hll(dsl, "schema", "good.hll", MINIMAL_HLL)
        write_hll(dsl, "base", "bad.hll", "totally !!! invalid @#$\n")

        pipeline = BuildPipeline(
            dsl_root=dsl,
            ontology_root=build_env["ontology_root"],
            verbose=False,
        )
        result = pipeline.run()

        assert not result.ok
        assert build_env["base_yaml"].read_text(encoding="utf-8") == original_yaml
        # No .lp files should have been created
        assert len(list(build_env["ontology_root"].rglob("*.lp"))) == 0

    def test_compile_failure_preserves_base_yaml(self, build_env):
        """If Phase 3 compilation fails, base.yaml and ontology are unchanged.

        This is the key atomicity test: Phase 2 merges a new predicate into
        the registry (in memory), but if compilation fails, nothing should
        be written to disk.
        """
        dsl = build_env["dsl_root"]
        original_yaml = build_env["base_yaml"].read_text(encoding="utf-8")

        # Declare a new predicate (valid syntax, gets merged in Phase 2)
        # then use a predicate that doesn't exist (will fail type checking in Phase 3)
        write_hll(
            dsl,
            "schema",
            "decl.hll",
            """\
            @world(base)
            @declare(atomicity_test_pred, [food], hebrew="a", english="a")
            atomicity_test_pred(chicken).
            """,
        )
        write_hll(
            dsl,
            "engine",
            "bad_syntax.hll",
            """\
            @world(base)
            this is not valid HLL syntax!!!
            """,
        )

        pipeline = BuildPipeline(
            dsl_root=dsl,
            ontology_root=build_env["ontology_root"],
            verbose=False,
        )
        result = pipeline.run()

        # Compilation should fail due to parse error
        assert not result.ok

        # base.yaml must NOT have been modified (atomicity guarantee)
        assert build_env["base_yaml"].read_text(encoding="utf-8") == original_yaml

        # No .lp files should exist
        assert len(list(build_env["ontology_root"].rglob("*.lp"))) == 0

    def test_successful_build_writes_all_outputs(self, build_env):
        """On success, all outputs are written: base.yaml, .lp files, meta.lp."""
        dsl = build_env["dsl_root"]

        write_hll(
            dsl,
            "schema",
            "new.hll",
            """\
            @world(base)
            @declare(atomicity_success_pred, [food], hebrew="a", english="a")
            atomicity_success_pred(chicken).
            """,
        )

        pipeline = BuildPipeline(
            dsl_root=dsl,
            ontology_root=build_env["ontology_root"],
            verbose=False,
        )
        result = pipeline.run()

        assert result.ok
        # .lp file written
        assert (build_env["ontology_root"] / "schema" / "new.lp").exists()
        # meta.lp written
        assert (build_env["ontology_root"] / "meta.lp").exists()
        # base.yaml updated with new predicate
        with open(build_env["base_yaml"], encoding="utf-8") as f:
            data = yaml.safe_load(f)
        pred_names = [p["name"] for p in data["predicates"]]
        assert "atomicity_success_pred" in pred_names


class TestLayerOrder:
    """Verify layer ordering constants."""

    def test_layer_order_contains_expected(self):
        assert "schema" in LAYER_ORDER
        assert "base" in LAYER_ORDER
        assert "worlds" in LAYER_ORDER
        assert "corpus" in LAYER_ORDER

    def test_schema_first(self):
        assert LAYER_ORDER[0] == "schema"

    def test_corpus_last(self):
        assert LAYER_ORDER[-1] == "corpus"


def test_base_world_in_registry():
    """Issue #9: root `base` world must be present in the predicate registry.

    Reads the committed base.yaml and asserts base is listed as a
    rootless world (parents: []). Catches regressions where the grammar
    change, worlds/base.hll edit, or YAMLMerger behavior breaks the root
    world's propagation into the registry.
    """
    with REAL_BASE_YAML.open(encoding="utf-8") as f:
        vocab = yaml.safe_load(f)
    world_names = [w["name"] for w in vocab.get("worlds", [])]
    assert "base" in world_names, (
        f"'base' missing from base.yaml worlds. Current worlds: {world_names}"
    )
    base_entry = next(w for w in vocab["worlds"] if w["name"] == "base")
    assert base_entry.get("parents", []) == [], (
        f"'base' should have empty parents list, got: {base_entry.get('parents')}"
    )


def test_base_world_in_meta_lp():
    """Issue #9: meta.lp must emit `world_def(base).` so the viz graph
    includes the root node.

    Reads the generated meta.lp directly. This catches gaps in
    viz/generate_meta.py where a valid registry entry fails to produce
    a world_def fact.
    """
    meta_path = PROJECT_ROOT / "mistaber" / "ontology" / "meta.lp"
    content = meta_path.read_text(encoding="utf-8")
    assert "world_def(base)." in content, (
        "meta.lp does not emit world_def(base). — the viz/dashboard graph "
        "will be missing the root node."
    )
    # Root worlds must NOT emit world_parent rows (nothing to parent to).
    assert "world_parent(base," not in content, (
        "meta.lp emits a world_parent row for base — but base is the root "
        "world with no parent."
    )
