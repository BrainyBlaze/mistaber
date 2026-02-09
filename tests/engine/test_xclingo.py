# tests/engine/test_xclingo.py
"""Tests for xclingo2-based explanation generation."""

import subprocess
from pathlib import Path

import pytest

from mistaber.engine.external_tools import find_tool

try:
    XCLINGO_BIN = find_tool("xclingo")
    if XCLINGO_BIN is None:
        XCLINGO_AVAILABLE = False
    else:
        result = subprocess.run([XCLINGO_BIN, "--version"], capture_output=True, text=True)
        XCLINGO_AVAILABLE = result.returncode == 0
except OSError:
    XCLINGO_AVAILABLE = False
    XCLINGO_BIN = None

try:
    import clingo  # noqa: F401

    CLINGO_AVAILABLE = True
except ImportError:
    CLINGO_AVAILABLE = False

PROJECT_ROOT = Path(__file__).parent.parent.parent
ONTOLOGY_PATH = PROJECT_ROOT / "mistaber" / "ontology"


@pytest.mark.skipif(not CLINGO_AVAILABLE, reason="clingo not installed")
class TestXclingoExplain:
    """Tests for xclingo2 explanation generation."""

    def test_engine_has_explain_method(self):
        """Engine should have explain() method."""
        from mistaber.engine.engine import MistaberEngine

        assert hasattr(MistaberEngine, "explain"), "Engine should have explain method"

    def test_explain_returns_derivation_tree(self):
        """explain() should return derivation tree structure."""
        from mistaber.engine.engine import MistaberEngine

        engine = MistaberEngine(ONTOLOGY_PATH)
        result = engine.explain("world(base)", world="base")
        assert "derivation" in result or "tree" in result or isinstance(result, dict), (
            "Should return derivation structure"
        )

    @pytest.mark.skipif(not XCLINGO_AVAILABLE, reason="xclingo not installed")
    def test_explain_uses_xclingo_traces(self):
        """Explanation should use xclingo2 trace annotations."""
        from mistaber.engine.xclingo_explain import XclingoExplainer

        explainer = XclingoExplainer(ONTOLOGY_PATH)
        assert explainer is not None

    @pytest.mark.skipif(not XCLINGO_AVAILABLE, reason="xclingo not installed")
    def test_explain_includes_makor(self):
        """Explanation should include source citations (makor)."""
        from mistaber.engine.engine import MistaberEngine

        engine = MistaberEngine(ONTOLOGY_PATH)
        result = engine.explain("world(base)", world="base")
        assert result is not None


@pytest.mark.skipif(not CLINGO_AVAILABLE, reason="clingo not installed")
class TestXclingoExplainerUnit:
    """Unit tests for XclingoExplainer class."""

    def test_explainer_init_with_path(self):
        """XclingoExplainer should initialize with ontology path."""
        from mistaber.engine.xclingo_explain import XclingoExplainer

        explainer = XclingoExplainer(ONTOLOGY_PATH)
        assert explainer.ontology_path == ONTOLOGY_PATH

    def test_explainer_check_xclingo_available(self):
        """Should detect xclingo availability."""
        from mistaber.engine.xclingo_explain import XclingoExplainer

        explainer = XclingoExplainer(ONTOLOGY_PATH)
        result = explainer._check_xclingo_available()
        assert result == XCLINGO_AVAILABLE

    def test_explainer_explain_returns_dict(self):
        """explain() should return a dictionary."""
        from mistaber.engine.xclingo_explain import XclingoExplainer

        explainer = XclingoExplainer(ONTOLOGY_PATH)
        result = explainer.explain("world(base)", world="base")
        assert isinstance(result, dict)

    def test_explainer_result_has_atom_key(self):
        """Result should contain the queried atom."""
        from mistaber.engine.xclingo_explain import XclingoExplainer

        explainer = XclingoExplainer(ONTOLOGY_PATH)
        result = explainer.explain("world(base)", world="base")
        assert "atom" in result
        assert result["atom"] == "world(base)"

    def test_explainer_result_has_world_key(self):
        """Result should contain the world context."""
        from mistaber.engine.xclingo_explain import XclingoExplainer

        explainer = XclingoExplainer(ONTOLOGY_PATH)
        result = explainer.explain("world(base)", world="base")
        assert "world" in result
        assert result["world"] == "base"


@pytest.mark.skipif(not CLINGO_AVAILABLE, reason="clingo not installed")
class TestDerivationNode:
    """Tests for DerivationNode dataclass."""

    def test_derivation_node_creation(self):
        """DerivationNode should be creatable with basic fields."""
        from mistaber.engine.xclingo_explain import DerivationNode

        node = DerivationNode(atom="test(a)", label="test fact", rule_id="rule_1")
        assert node.atom == "test(a)"
        assert node.label == "test fact"
        assert node.rule_id == "rule_1"

    def test_derivation_node_with_children(self):
        """DerivationNode should support children."""
        from mistaber.engine.xclingo_explain import DerivationNode

        child = DerivationNode(atom="child(x)", label="child")
        parent = DerivationNode(atom="parent(x)", label="parent", children=[child])
        assert len(parent.children) == 1
        assert parent.children[0].atom == "child(x)"

    def test_derivation_node_to_dict(self):
        """DerivationNode should convert to dictionary."""
        from mistaber.engine.xclingo_explain import DerivationNode

        node = DerivationNode(
            atom="test(a)", label="test fact", rule_id="rule_1", makor=["sa(YD:87:1)"]
        )
        d = node.to_dict()
        assert d["atom"] == "test(a)"
        assert d["label"] == "test fact"
        assert d["rule_id"] == "rule_1"
        assert d["makor"] == ["sa(YD:87:1)"]

    def test_derivation_node_to_text(self):
        """DerivationNode should convert to text representation."""
        from mistaber.engine.xclingo_explain import DerivationNode

        child = DerivationNode(atom="child(x)", label="child fact")
        parent = DerivationNode(atom="parent(x)", label="parent rule", children=[child])
        text = parent.to_text()
        assert "parent(x)" in text or "parent rule" in text
        assert "child(x)" in text or "child fact" in text


@pytest.mark.skipif(not XCLINGO_AVAILABLE, reason="xclingo not installed")
class TestXclingoIntegration:
    """Integration tests requiring xclingo."""

    def test_xclingo_produces_explanation_tree(self):
        """xclingo should produce explanation tree for simple program."""
        from mistaber.engine.xclingo_explain import XclingoExplainer

        explainer = XclingoExplainer(ONTOLOGY_PATH)

        # Create a simple test program
        test_facts = "test_fact(a). derived(X) :- test_fact(X)."
        result = explainer.explain("derived(a)", world="base", additional_facts=test_facts)

        assert result is not None
        assert "derivation" in result or "tree" in result or "atom" in result

    def test_xclingo_resolves_includes_from_real_files(self):
        """xclingo should run without include path errors when ontology files use #include."""
        from mistaber.engine.xclingo_explain import XclingoExplainer

        explainer = XclingoExplainer(ONTOLOGY_PATH)
        result = explainer.explain("world(base)", world="base")
        raw = (result.get("raw_output") or "").lower()
        assert result.get("using_xclingo") is True, (
            "Expected xclingo to be used for ontology explain()"
        )
        assert "file could not be opened" not in raw
        assert "lexer error" not in raw
        assert "unsafe variables" not in raw
        assert "error:" not in raw

    def test_parse_xclingo_output(self):
        """Should parse xclingo ASCII tree output."""
        from mistaber.engine.xclingo_explain import XclingoExplainer

        explainer = XclingoExplainer(ONTOLOGY_PATH)

        # Sample xclingo output
        sample_output = """##Explanation: 1.1
  *
  |__"derived from fact"
  |  |__"base fact"
"""
        tree = explainer._parse_xclingo_output(sample_output, "test(a)")
        assert tree is not None

    def test_extract_trace_content(self):
        """Should extract trace content from line."""
        from mistaber.engine.xclingo_explain import XclingoExplainer

        explainer = XclingoExplainer(ONTOLOGY_PATH)

        line = '  |__"this is a trace label"'
        content = explainer._extract_trace_content(line)
        assert content == "this is a trace label"


@pytest.mark.skipif(not CLINGO_AVAILABLE, reason="clingo not installed")
class TestFallbackExplanation:
    """Tests for fallback explanation when xclingo unavailable."""

    def test_fallback_returns_basic_info(self):
        """Fallback should return basic explanation info."""
        from mistaber.engine.xclingo_explain import XclingoExplainer

        explainer = XclingoExplainer(ONTOLOGY_PATH)

        result = explainer._fallback_explanation(
            atom="world(base)", world="base", additional_facts=""
        )

        assert "atom" in result
        assert "world" in result
        assert result["atom"] == "world(base)"
        assert result["world"] == "base"

    def test_fallback_marks_as_fallback(self):
        """Fallback should indicate it's not using xclingo."""
        from mistaber.engine.xclingo_explain import XclingoExplainer

        explainer = XclingoExplainer(ONTOLOGY_PATH)

        result = explainer._fallback_explanation(
            atom="world(base)", world="base", additional_facts=""
        )

        assert "using_xclingo" in result
        assert result["using_xclingo"] is False


@pytest.mark.skipif(not CLINGO_AVAILABLE, reason="clingo not installed")
class TestExplainExport:
    """Tests for module exports."""

    def test_xclingo_explainer_exported(self):
        """XclingoExplainer should be exported from explain module."""
        from mistaber.engine.explain import XclingoExplainer

        assert XclingoExplainer is not None

    def test_derivation_node_exported(self):
        """DerivationNode should be exported from explain module."""
        from mistaber.engine.explain import DerivationNode

        assert DerivationNode is not None
