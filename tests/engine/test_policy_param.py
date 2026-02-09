# tests/engine/test_policy_param.py
"""Tests for policy parameter in query methods."""

from pathlib import Path

PROJECT_ROOT = Path(__file__).parent.parent.parent


class TestQueryPolicyParameter:
    """Test query() accepts policy parameter."""

    def test_query_accepts_policy_parameter(self):
        """query() should accept policy parameter without error."""
        from mistaber.engine.engine import MistaberEngine

        ontology_path = PROJECT_ROOT / "mistaber" / "ontology"
        engine = MistaberEngine(ontology_path)
        # Should not raise
        results = engine.query("world(X)", policy={"safek_issur": "lenient"})
        assert isinstance(results, list)

    def test_query_policy_overrides_config(self):
        """query() policy should override configured policy."""
        from mistaber.engine.engine import MistaberEngine

        ontology_path = PROJECT_ROOT / "mistaber" / "ontology"
        engine = MistaberEngine(ontology_path)
        engine.configure(policy={"safek_issur": "strict"})
        # Query with override - should not raise
        results = engine.query("world(X)", policy={"safek_issur": "lenient"})
        assert isinstance(results, list)


class TestComparePolicyParameter:
    """Test compare() accepts policy parameter."""

    def test_compare_accepts_policy_parameter(self):
        """compare() should accept policy parameter."""
        from mistaber.engine.engine import MistaberEngine

        ontology_path = PROJECT_ROOT / "mistaber" / "ontology"
        engine = MistaberEngine(ontology_path)
        results = engine.compare("world(X)", policy={"safek_issur": "lenient"})
        assert isinstance(results, dict)


class TestAnalyzePolicyParameter:
    """Test analyze() accepts policy parameter."""

    def test_analyze_accepts_policy_parameter(self):
        """analyze() should accept policy parameter."""
        from mistaber.engine.engine import MistaberEngine

        ontology_path = PROJECT_ROOT / "mistaber" / "ontology"
        engine = MistaberEngine(ontology_path)
        results = engine.analyze("food(x).", policy={"safek_issur": "lenient"})
        assert isinstance(results, dict)
