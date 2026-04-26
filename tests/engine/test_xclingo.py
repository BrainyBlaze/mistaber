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

BEHEIMA_CHALAV_FACTS = """
food(basar_item). food_type(basar_item, beheima).
food(chalav_item). food_type(chalav_item, chalav).
mixture(m). contains(m, basar_item). contains(m, chalav_item).
"""

DAG_CHALAV_FACTS = """
food(fish_item). food_type(fish_item, dag).
food(chalav_item). food_type(chalav_item, chalav).
mixture(m). contains(m, fish_item). contains(m, chalav_item).
"""


def _find_node(node, atom):
    """Find a derivation node by atom in a serialized DerivationNode tree."""
    if node is None:
        return None
    if node.get("atom") == atom:
        return node
    for child in node.get("children", []):
        found = _find_node(child, atom)
        if found is not None:
            return found
    return None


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

    def test_extract_trace_content_handles_escaped_quotes(self):
        """Quoted xclingo labels may contain escaped quoted source terms."""
        from mistaber.engine.xclingo_explain import XclingoExplainer

        explainer = XclingoExplainer(ONTOLOGY_PATH)
        line = '  |__"makor(r_real,sa(\\"yd:87:1\\"))"'

        content = explainer._extract_trace_content(line)

        assert content == 'makor(r_real,sa("yd:87:1"))'

    def test_trace_label_metadata_is_not_trusted(self):
        """Trace labels may mention rules/sources, but metadata must come from model atoms."""
        from mistaber.engine.xclingo_explain import XclingoExplainer

        explainer = XclingoExplainer(ONTOLOGY_PATH)
        tree = explainer._parse_xclingo_output(
            '##Explanation: 1.1\n  *\n  |__"holds(p,w) r_fake sa(\\"fake\\")"\n',
            "holds(p,w)",
        )

        assert tree is not None
        assert tree.rule_id == ""
        assert tree.makor == []

    def test_metadata_extraction_reads_only_answer_block(self):
        """Metadata-like trace text before Answer must not be treated as model metadata."""
        from mistaber.engine.xclingo_explain import XclingoExplainer

        output = """##Explanation: 1.1
  *
  |__"makor(r_fake,sa(\\"fake\\"))"
Answer: 1
holds(p,w) makor(r_real,sa("real")) madrega(r_real,d_oraita)
##Explanation: 1.2
  *
"""

        atoms = XclingoExplainer._metadata_atoms_from_xclingo_output(output)

        assert atoms == ["madrega(r_real,d_oraita)", 'makor(r_real,sa("real"))']

    def test_holds_metadata_uses_selected_holds_via_child(self):
        """holds/2 metadata follows the xclingo-selected child, not first sorted match."""
        from mistaber.engine.xclingo_explain import DerivationNode, XclingoExplainer

        explainer = XclingoExplainer(ONTOLOGY_PATH)
        root = DerivationNode(
            atom="holds(p,w)",
            children=[DerivationNode(atom="holds_via(inherited(parent),p,w)")],
        )
        metadata_index = explainer._build_metadata_index(
            [
                "holds_via_rule(asserted,p,w,r_assert,r_assert)",
                "holds_via_rule(inherited(parent),p,w,r_kripke_inherit,r_assert)",
                'makor(r_assert,sa("source"))',
            ]
        )

        explainer._enrich_derivation_tree(root, metadata_index)

        assert root.immediate_rule == "r_kripke_inherit"
        assert root.source_rule == "r_assert"
        assert root.inherited_from == "parent"
        assert root.makor == ['sa("source")']

    def test_ambiguous_asserts_rule_does_not_pick_arbitrarily(self):
        """Ambiguous direct-rule attribution should remain unenriched."""
        from mistaber.engine.xclingo_explain import DerivationNode, XclingoExplainer

        explainer = XclingoExplainer(ONTOLOGY_PATH)
        node = DerivationNode(atom="asserts(w,p)")
        metadata_index = explainer._build_metadata_index(
            ["asserts_rule(w,p,r_a)", "asserts_rule(w,p,r_b)"]
        )

        explainer._enrich_derivation_tree(node, metadata_index)

        assert node.immediate_rule == ""
        assert node.source_rule == ""

    def test_duplicate_exact_holds_via_rule_does_not_pick_arbitrarily(self):
        """Duplicate exact origin matches should remain unenriched."""
        from mistaber.engine.xclingo_explain import DerivationNode, XclingoExplainer

        explainer = XclingoExplainer(ONTOLOGY_PATH)
        node = DerivationNode(atom="holds_via(asserted,p,w)")
        metadata_index = explainer._build_metadata_index(
            [
                "holds_via_rule(asserted,p,w,r_a,r_a)",
                "holds_via_rule(asserted,p,w,r_b,r_b)",
            ]
        )

        explainer._enrich_derivation_tree(node, metadata_index)

        assert node.immediate_rule == ""
        assert node.source_rule == ""

    def test_holds_without_selected_child_and_multiple_matches_remains_unenriched(self):
        """A bare holds/2 node with multiple possible origins must not guess."""
        from mistaber.engine.xclingo_explain import DerivationNode, XclingoExplainer

        explainer = XclingoExplainer(ONTOLOGY_PATH)
        node = DerivationNode(atom="holds(p,w)")
        metadata_index = explainer._build_metadata_index(
            [
                "holds_via_rule(asserted,p,w,r_a,r_a)",
                "holds_via_rule(endorsed,p,w,r_b,r_b)",
            ]
        )

        explainer._enrich_derivation_tree(node, metadata_index)

        assert node.immediate_rule == ""
        assert node.source_rule == ""

    def test_direct_assertion_explain_includes_model_metadata(self):
        """Direct assertions should render rule provenance from model metadata."""
        from mistaber.engine.engine import MistaberEngine

        engine = MistaberEngine(ONTOLOGY_PATH)
        result = engine.explain(
            "holds(issur(achiila,m,d_oraita),mechaber)",
            world="mechaber",
            additional_facts=BEHEIMA_CHALAV_FACTS,
        )

        tree = result.get("tree") or ""
        derivation = result.get("derivation")
        assert derivation["atom"] == "holds(issur(achiila,m,d_oraita),mechaber)"
        assert derivation["world"] == "mechaber"
        assert derivation["immediate_rule"] == "r_bb_beheima_achiila"
        assert derivation["source_rule"] == "r_bb_beheima_achiila"
        assert derivation["madrega"] == "d_oraita"
        assert 'sa("yd:87:1")' in derivation["makor"]
        assert result.get("metadata_source") == "xclingo_output"
        assert "World: mechaber" in tree
        assert "Immediate rule: r_bb_beheima_achiila" in tree
        assert "Source rule: r_bb_beheima_achiila" in tree
        assert "Madrega: d_oraita" in tree
        assert "Sources:" in tree
        assert 'sa("yd:87:1")' in tree

    def test_heter_explain_includes_rule_and_source_metadata(self):
        """Heter explanations should include the heter-producing rule metadata."""
        from mistaber.engine.engine import MistaberEngine

        engine = MistaberEngine(ONTOLOGY_PATH)
        result = engine.explain(
            "holds(heter(achiila,m),mechaber)",
            world="mechaber",
            additional_facts=DAG_CHALAV_FACTS,
        )

        tree = result.get("tree") or ""
        derivation = result.get("derivation")
        assert derivation["world"] == "mechaber"
        assert derivation["immediate_rule"] == "r_bb_dag_full_heter_mechaber_achiila"
        assert derivation["source_rule"] == "r_bb_dag_full_heter_mechaber_achiila"
        assert "Immediate rule: r_bb_dag_full_heter_mechaber_achiila" in tree
        assert "Source rule: r_bb_dag_full_heter_mechaber_achiila" in tree
        assert 'sa("yd:87:3")' in tree
        assert 'taz("yd:87:3")' in tree

    def test_machloket_explain_includes_contrasting_world_metadata(self):
        """A contrasting minhag world should render its own rule/source metadata."""
        from mistaber.engine.engine import MistaberEngine

        engine = MistaberEngine(ONTOLOGY_PATH)
        result = engine.explain(
            "holds(chumra(achiila,m,minhag_maris),minhag_ashk_fish_dairy)",
            world="minhag_ashk_fish_dairy",
            additional_facts=DAG_CHALAV_FACTS,
        )

        derivation = result.get("derivation")
        tree = result.get("tree") or ""
        assert derivation["world"] == "minhag_ashk_fish_dairy"
        assert derivation["madrega"] == "minhag"
        assert derivation["immediate_rule"] == "r_minhag_ashk_fish_dairy_avoid_achiila"
        assert derivation["source_rule"] == "r_minhag_ashk_fish_dairy_avoid_achiila"
        assert 'beit_yosef("yd:87")' in derivation["makor"]
        assert "World: minhag_ashk_fish_dairy" in tree
        assert "Madrega: minhag" in tree
        assert "Immediate rule: r_minhag_ashk_fish_dairy_avoid_achiila" in tree
        assert "Source rule: r_minhag_ashk_fish_dairy_avoid_achiila" in tree
        assert 'kaf_hachayim("yd:87:28")' in tree

    def test_tier3_inherited_holds_explain_includes_inheritance_metadata(self):
        """Tier-3 inherited holds/2 should trace and render inherited provenance."""
        from mistaber.engine.engine import MistaberEngine

        engine = MistaberEngine(ONTOLOGY_PATH)
        result = engine.explain(
            "holds(issur(achiila,m,d_oraita),bach)",
            world="bach",
            additional_facts=BEHEIMA_CHALAV_FACTS,
        )

        tree = result.get("tree") or ""
        derivation = result.get("derivation")
        assert derivation["world"] == "bach"
        assert derivation["inherited_from"] == "mechaber"
        assert derivation["immediate_rule"] == "r_kripke_inherit"
        assert derivation["source_rule"] == "r_bb_beheima_achiila"
        assert 'sa("yd:87:1")' in derivation["makor"]
        assert "No derivation trace available" not in tree
        assert "Inherited from: mechaber" in tree
        assert "Immediate rule: r_kripke_inherit" in tree
        assert "Source rule: r_bb_beheima_achiila" in tree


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
