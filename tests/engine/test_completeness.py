# tests/engine/test_completeness.py
"""Tests for completeness checking (OWA predicate value verification).

In Open World Assumption (OWA), missing facts are unknown, not false.
Before querying, we must check if all required OWA predicates have values -
otherwise the query result is uncertain (safek).

This module tests:
- MissingFact dataclass
- CompletenessChecker class
- Engine integration (check_completeness and query_with_completeness)
"""

from pathlib import Path

import pytest

try:
    import clingo  # noqa: F401

    CLINGO_AVAILABLE = True
except ImportError:
    CLINGO_AVAILABLE = False


PROJECT_ROOT = Path(__file__).parent.parent.parent
ONTOLOGY_PATH = PROJECT_ROOT / "mistaber" / "ontology"


class TestCompletenessModuleExists:
    """Tests that the completeness module exists and has correct structure."""

    def test_completeness_module_exists(self):
        """Completeness module should be importable."""
        from mistaber.engine.completeness import (
            CompletenessChecker,
            MissingFact,
        )

        assert MissingFact is not None
        assert CompletenessChecker is not None

    def test_missing_fact_is_dataclass(self):
        """MissingFact should be a dataclass with required fields."""
        import dataclasses

        from mistaber.engine.completeness import MissingFact

        assert dataclasses.is_dataclass(MissingFact)

        # Check required fields
        field_names = [f.name for f in dataclasses.fields(MissingFact)]
        assert "predicate" in field_names
        assert "entity" in field_names
        assert "question" in field_names
        assert "is_owa" in field_names

    def test_missing_fact_can_be_instantiated(self):
        """MissingFact should be instantiable with required fields."""
        from mistaber.engine.completeness import MissingFact

        mf = MissingFact(
            predicate="is_kosher", entity="chicken", question="Is the chicken kosher?", is_owa=True
        )
        assert mf.predicate == "is_kosher"
        assert mf.entity == "chicken"
        assert mf.question == "Is the chicken kosher?"
        assert mf.is_owa is True

    def test_completeness_checker_has_owa_predicates(self):
        """CompletenessChecker should have OWA_PREDICATES attribute."""
        from mistaber.engine.completeness import CompletenessChecker

        assert hasattr(CompletenessChecker, "OWA_PREDICATES")
        assert isinstance(CompletenessChecker.OWA_PREDICATES, dict)

    def test_completeness_checker_owa_predicates_has_expected_entries(self):
        """OWA_PREDICATES should include key predicates from base.yaml."""
        from mistaber.engine.completeness import CompletenessChecker

        # These are OWA predicates from base.yaml (cwa: false)
        expected_owa_predicates = [
            "is_kosher",
            "is_treif",
            "is_d_oraita",
            "is_d_rabanan",
            "assur",
            "mutar",
            "safek",
        ]

        for pred in expected_owa_predicates:
            assert pred in CompletenessChecker.OWA_PREDICATES, (
                f"Expected OWA predicate '{pred}' in OWA_PREDICATES"
            )


@pytest.mark.skipif(not CLINGO_AVAILABLE, reason="clingo not installed")
class TestCompletenessCheckerWithAllFacts:
    """Tests for check_completeness when all required facts are present."""

    def test_known_fact_extraction_tolerates_shown_metadata_atoms(self):
        """Expanded #show metadata should not mask missing OWA values."""
        from mistaber.engine.completeness import CompletenessChecker
        from mistaber.engine.engine import MistaberEngine

        engine = MistaberEngine(ONTOLOGY_PATH)
        checker = CompletenessChecker(engine)

        facts = checker._extract_known_facts()
        assert any(fact.startswith("rule(") for fact in facts)
        assert any(fact.startswith("makor(") for fact in facts)
        assert any(fact.startswith("scope(") for fact in facts)

        facts_with_entity = set(facts)
        facts_with_entity.add("is_food(chicken).")
        is_complete, missing = checker.check_completeness("is_kosher(chicken)", facts_with_entity)

        assert is_complete is False
        assert any(mf.predicate == "is_kosher" and mf.entity == "chicken" for mf in missing)

    def test_check_completeness_with_all_facts_returns_true(self):
        """When all OWA predicates have values, check_completeness returns True."""
        from mistaber.engine.completeness import CompletenessChecker
        from mistaber.engine.engine import MistaberEngine

        engine = MistaberEngine(ONTOLOGY_PATH)
        checker = CompletenessChecker(engine)

        # A scenario where we query about a food with all known facts
        # Add facts for the entity we're querying about
        facts = {
            "is_food(chicken).",
            "food_cat(chicken, basar).",
            "is_kosher(chicken).",  # OWA predicate - provided
        }

        # Query about kosher status - OWA predicate is provided
        query = "is_kosher(chicken)"
        is_complete, missing = checker.check_completeness(query, facts)

        assert is_complete is True
        assert len(missing) == 0

    def test_check_completeness_with_derived_predicate_and_base_facts(self):
        """Derived predicates don't require direct assertion if base facts present."""
        from mistaber.engine.completeness import CompletenessChecker
        from mistaber.engine.engine import MistaberEngine

        engine = MistaberEngine(ONTOLOGY_PATH)
        checker = CompletenessChecker(engine)

        # Provide base facts that could derive permitted status
        facts = {
            "is_food(item1).",
            "food_cat(item1, parve).",
            "is_kosher(item1).",  # Explicitly marked kosher
        }

        # Query derived predicate - base facts are provided
        query = "permitted(item1)"
        is_complete, missing = checker.check_completeness(query, facts)

        # Derived predicates with base facts present should be complete
        assert is_complete is True

    def test_check_completeness_empty_facts_with_cwa_query(self):
        """CWA predicates with no facts are complete (closed world = false)."""
        from mistaber.engine.completeness import CompletenessChecker
        from mistaber.engine.engine import MistaberEngine

        engine = MistaberEngine(ONTOLOGY_PATH)
        checker = CompletenessChecker(engine)

        # Query a CWA predicate with no facts
        facts = set()
        query = "is_food(X)"  # CWA predicate

        is_complete, missing = checker.check_completeness(query, facts)

        # CWA predicates are complete (absence = false)
        assert is_complete is True


@pytest.mark.skipif(not CLINGO_AVAILABLE, reason="clingo not installed")
class TestCompletenessCheckerMissingOWA:
    """Tests for check_completeness when OWA predicates are missing."""

    def test_check_completeness_missing_owa_predicate(self):
        """Missing OWA predicate for queried entity returns incomplete."""
        from mistaber.engine.completeness import CompletenessChecker
        from mistaber.engine.engine import MistaberEngine

        engine = MistaberEngine(ONTOLOGY_PATH)
        checker = CompletenessChecker(engine)

        # We have a food but don't know if it's kosher
        facts = {
            "is_food(mystery_meat).",
            "food_cat(mystery_meat, basar).",
            # is_kosher(mystery_meat) is NOT provided - this is unknown
        }

        # Query about kosher status when it's unknown
        query = "is_kosher(mystery_meat)"
        is_complete, missing = checker.check_completeness(query, facts)

        assert is_complete is False
        assert len(missing) >= 1
        assert any(mf.predicate == "is_kosher" for mf in missing)
        assert any(mf.entity == "mystery_meat" for mf in missing)

    def test_check_completeness_missing_multiple_owa_predicates(self):
        """Multiple missing OWA predicates are all reported."""
        from mistaber.engine.completeness import CompletenessChecker
        from mistaber.engine.engine import MistaberEngine

        engine = MistaberEngine(ONTOLOGY_PATH)
        checker = CompletenessChecker(engine)

        # Minimal facts - missing multiple OWA predicates
        facts = {
            "is_food(unknown_item).",
            "food_cat(unknown_item, basar).",
        }

        # Query that depends on OWA predicates
        query = "assur(unknown_item)"
        is_complete, missing = checker.check_completeness(query, facts)

        assert is_complete is False
        # Should report missing OWA predicates relevant to the query
        assert len(missing) >= 1
        # All missing should be OWA predicates
        for mf in missing:
            assert mf.is_owa is True

    def test_check_completeness_partial_owa_coverage(self):
        """Some OWA predicates present, others missing."""
        from mistaber.engine.completeness import CompletenessChecker
        from mistaber.engine.engine import MistaberEngine

        engine = MistaberEngine(ONTOLOGY_PATH)
        checker = CompletenessChecker(engine)

        # Some OWA predicates provided, others missing
        facts = {
            "is_food(partial_item).",
            "food_cat(partial_item, basar).",
            "is_kosher(partial_item).",  # OWA - provided
            # is_d_oraita, is_d_rabanan, etc. - NOT provided
        }

        # Query about madrega level
        query = "is_d_oraita(partial_item)"
        is_complete, missing = checker.check_completeness(query, facts)

        assert is_complete is False
        assert any(mf.predicate == "is_d_oraita" for mf in missing)


@pytest.mark.skipif(not CLINGO_AVAILABLE, reason="clingo not installed")
class TestCompletenessCheckerQuestions:
    """Tests for get_questions method that returns human-readable questions."""

    def test_check_returns_questions_with_predicate_info(self):
        """Missing facts include human-readable questions."""
        from mistaber.engine.completeness import CompletenessChecker
        from mistaber.engine.engine import MistaberEngine

        engine = MistaberEngine(ONTOLOGY_PATH)
        checker = CompletenessChecker(engine)

        facts = {
            "is_food(item_x).",
        }

        query = "is_kosher(item_x)"
        is_complete, missing = checker.check_completeness(query, facts)

        assert is_complete is False
        assert len(missing) >= 1

        # Check that question field is populated
        for mf in missing:
            assert mf.question is not None
            assert len(mf.question) > 0
            # Question should reference the entity
            assert mf.entity in mf.question or mf.predicate in mf.question

    def test_get_questions_returns_list_of_strings(self):
        """get_questions should return human-readable question strings."""
        from mistaber.engine.completeness import CompletenessChecker
        from mistaber.engine.engine import MistaberEngine

        engine = MistaberEngine(ONTOLOGY_PATH)
        checker = CompletenessChecker(engine)

        facts = {
            "is_food(query_item).",
        }

        query = "is_kosher(query_item)"
        questions = checker.get_questions(query, facts)

        assert isinstance(questions, list)
        for q in questions:
            assert isinstance(q, str)
            assert len(q) > 0

    def test_get_questions_empty_when_complete(self):
        """get_questions returns empty list when all facts present."""
        from mistaber.engine.completeness import CompletenessChecker
        from mistaber.engine.engine import MistaberEngine

        engine = MistaberEngine(ONTOLOGY_PATH)
        checker = CompletenessChecker(engine)

        facts = {
            "is_food(complete_item).",
            "is_kosher(complete_item).",
        }

        query = "is_kosher(complete_item)"
        questions = checker.get_questions(query, facts)

        assert questions == []


@pytest.mark.skipif(not CLINGO_AVAILABLE, reason="clingo not installed")
class TestEngineCheckCompleteness:
    """Tests for MistaberEngine.check_completeness integration."""

    def test_engine_has_check_completeness_method(self):
        """MistaberEngine should have check_completeness method."""
        from mistaber.engine.engine import MistaberEngine

        engine = MistaberEngine(ONTOLOGY_PATH)
        assert hasattr(engine, "check_completeness")
        assert callable(engine.check_completeness)

    def test_engine_check_completeness_signature(self):
        """check_completeness should accept query and facts, return tuple."""
        from mistaber.engine.engine import MistaberEngine

        engine = MistaberEngine(ONTOLOGY_PATH)

        facts = {"is_food(test_item).", "is_kosher(test_item)."}
        query = "is_kosher(test_item)"

        result = engine.check_completeness(query, facts)

        assert isinstance(result, tuple)
        assert len(result) == 2
        is_complete, missing = result
        assert isinstance(is_complete, bool)
        assert isinstance(missing, list)

    def test_engine_check_completeness_returns_missing_facts(self):
        """Engine check_completeness should return MissingFact objects."""
        from mistaber.engine.completeness import MissingFact
        from mistaber.engine.engine import MistaberEngine

        engine = MistaberEngine(ONTOLOGY_PATH)

        facts = {"is_food(incomplete_item)."}  # Missing kosher status
        query = "is_kosher(incomplete_item)"

        is_complete, missing = engine.check_completeness(query, facts)

        assert is_complete is False
        assert len(missing) >= 1
        for mf in missing:
            assert isinstance(mf, MissingFact)


@pytest.mark.skipif(not CLINGO_AVAILABLE, reason="clingo not installed")
class TestEngineQueryWithCompleteness:
    """Tests for MistaberEngine.query_with_completeness integration."""

    def test_engine_has_query_with_completeness_method(self):
        """MistaberEngine should have query_with_completeness method."""
        from mistaber.engine.engine import MistaberEngine

        engine = MistaberEngine(ONTOLOGY_PATH)
        assert hasattr(engine, "query_with_completeness")
        assert callable(engine.query_with_completeness)

    def test_engine_query_with_completeness_returns_dict(self):
        """query_with_completeness should return dict with expected keys."""
        from mistaber.engine.engine import MistaberEngine

        engine = MistaberEngine(ONTOLOGY_PATH)

        result = engine.query_with_completeness(
            pattern="world(X)", world="base", require_complete=False
        )

        assert isinstance(result, dict)
        assert "complete" in result
        assert "results" in result
        assert "missing" in result

    def test_engine_query_with_completeness_complete_true_when_cwa(self):
        """CWA predicates should report as complete."""
        from mistaber.engine.engine import MistaberEngine

        engine = MistaberEngine(ONTOLOGY_PATH)

        # world/1 is a CWA predicate (closed world - things are declared)
        result = engine.query_with_completeness(
            pattern="world(X)", world="base", require_complete=True
        )

        assert result["complete"] is True
        assert result["missing"] == []
        assert isinstance(result["results"], list)

    def test_engine_query_with_completeness_require_complete_false(self):
        """When require_complete=False, query runs even with missing facts."""
        from mistaber.engine.engine import MistaberEngine

        engine = MistaberEngine(ONTOLOGY_PATH)

        # OWA predicate with no facts
        result = engine.query_with_completeness(
            pattern="is_kosher(X)", world="base", require_complete=False
        )

        # Should still return results (even if empty)
        assert "results" in result
        assert isinstance(result["results"], list)

    def test_engine_query_with_completeness_require_complete_true_incomplete(self):
        """When require_complete=True and incomplete, results should be empty/marked."""
        from mistaber.engine.engine import MistaberEngine

        engine = MistaberEngine(ONTOLOGY_PATH)

        # Query OWA predicate without providing facts
        # This creates an incomplete scenario
        result = engine.query_with_completeness(
            pattern="is_kosher(mystery_food)",
            world="base",
            require_complete=True,
            additional_facts={"is_food(mystery_food)."},
        )

        # Should indicate incomplete
        assert result["complete"] is False
        # Missing facts should be reported
        assert len(result["missing"]) >= 1

    def test_engine_query_with_completeness_with_additional_facts(self):
        """query_with_completeness should accept and use additional_facts."""
        from mistaber.engine.engine import MistaberEngine

        engine = MistaberEngine(ONTOLOGY_PATH)

        additional = {
            "is_food(new_item).",
            "is_kosher(new_item).",
        }

        result = engine.query_with_completeness(
            pattern="is_kosher(new_item)",
            world="base",
            require_complete=True,
            additional_facts=additional,
        )

        assert result["complete"] is True
        assert result["missing"] == []


@pytest.mark.skipif(not CLINGO_AVAILABLE, reason="clingo not installed")
class TestCompletenessCheckerPredicateAnalysis:
    """Tests for internal predicate analysis methods."""

    def test_analyze_required_predicates_extracts_from_query(self):
        """_analyze_required_predicates should identify predicates in query."""
        from mistaber.engine.completeness import CompletenessChecker
        from mistaber.engine.engine import MistaberEngine

        engine = MistaberEngine(ONTOLOGY_PATH)
        checker = CompletenessChecker(engine)

        query = "is_kosher(item)"
        predicates = checker._analyze_required_predicates(query)

        assert "is_kosher" in predicates

    def test_analyze_required_predicates_handles_complex_queries(self):
        """Should handle queries with multiple predicates."""
        from mistaber.engine.completeness import CompletenessChecker
        from mistaber.engine.engine import MistaberEngine

        engine = MistaberEngine(ONTOLOGY_PATH)
        checker = CompletenessChecker(engine)

        # Complex pattern with nested terms
        query = "forbidden(some_food)"
        predicates = checker._analyze_required_predicates(query)

        # Should identify the predicate
        assert "forbidden" in predicates

    def test_fact_is_known_returns_true_when_present(self):
        """_fact_is_known should return True when fact exists."""
        from mistaber.engine.completeness import CompletenessChecker
        from mistaber.engine.engine import MistaberEngine

        engine = MistaberEngine(ONTOLOGY_PATH)
        checker = CompletenessChecker(engine)

        facts = {"is_kosher(item1)."}

        result = checker._fact_is_known("is_kosher", "item1", facts)
        assert result is True

    def test_fact_is_known_returns_false_when_missing(self):
        """_fact_is_known should return False when fact is missing."""
        from mistaber.engine.completeness import CompletenessChecker
        from mistaber.engine.engine import MistaberEngine

        engine = MistaberEngine(ONTOLOGY_PATH)
        checker = CompletenessChecker(engine)

        facts = {"is_food(item1)."}  # Different predicate

        result = checker._fact_is_known("is_kosher", "item1", facts)
        assert result is False

    def test_fact_is_known_handles_negation(self):
        """Should recognize negated facts as known."""
        from mistaber.engine.completeness import CompletenessChecker
        from mistaber.engine.engine import MistaberEngine

        engine = MistaberEngine(ONTOLOGY_PATH)
        checker = CompletenessChecker(engine)

        # Explicit negation is also a known value
        facts = {"-is_kosher(item1)."}

        result = checker._fact_is_known("is_kosher", "item1", facts)
        assert result is True  # Negation counts as known


@pytest.mark.skipif(not CLINGO_AVAILABLE, reason="clingo not installed")
class TestCompletenessCheckerPredicateRegistry:
    """Tests for predicate registry loading from base.yaml."""

    def test_load_predicate_registry_from_yaml(self):
        """_load_predicate_registry should load from dsl/vocabulary/base.yaml."""
        from mistaber.engine.completeness import CompletenessChecker
        from mistaber.engine.engine import MistaberEngine

        engine = MistaberEngine(ONTOLOGY_PATH)
        checker = CompletenessChecker(engine)

        # Verify registry was loaded
        assert hasattr(checker, "_registry")

        # If base.yaml exists and was loaded, should have predicates
        base_yaml = PROJECT_ROOT / "mistaber" / "dsl" / "vocabulary" / "base.yaml"
        if base_yaml.exists():
            assert checker._registry is not None

    def test_owa_predicates_match_registry(self):
        """OWA_PREDICATES should match cwa=false predicates from registry."""
        from mistaber.engine.completeness import CompletenessChecker
        from mistaber.engine.engine import MistaberEngine

        engine = MistaberEngine(ONTOLOGY_PATH)
        _checker = CompletenessChecker(engine)  # noqa: F841

        # These are explicitly marked cwa: false in base.yaml
        known_owa = ["is_kosher", "is_treif", "assur", "mutar", "safek"]

        for pred in known_owa:
            if pred in CompletenessChecker.OWA_PREDICATES:
                # Should have signature info
                pred_info = CompletenessChecker.OWA_PREDICATES[pred]
                assert "signature" in pred_info or "question_template" in pred_info


@pytest.mark.skipif(not CLINGO_AVAILABLE, reason="clingo not installed")
class TestCompletenessEdgeCases:
    """Tests for edge cases and error handling."""

    def test_empty_query_string(self):
        """Empty query should be handled gracefully."""
        from mistaber.engine.completeness import CompletenessChecker
        from mistaber.engine.engine import MistaberEngine

        engine = MistaberEngine(ONTOLOGY_PATH)
        checker = CompletenessChecker(engine)

        facts = set()
        query = ""

        # Should not raise, should return complete (nothing to check)
        is_complete, missing = checker.check_completeness(query, facts)
        assert is_complete is True

    def test_malformed_query_handled(self):
        """Malformed query should be handled without crashing."""
        from mistaber.engine.completeness import CompletenessChecker
        from mistaber.engine.engine import MistaberEngine

        engine = MistaberEngine(ONTOLOGY_PATH)
        checker = CompletenessChecker(engine)

        facts = set()
        query = "not_a_valid_predicate((("

        # Should not crash
        try:
            is_complete, missing = checker.check_completeness(query, facts)
            # If it returns, either result is acceptable
            assert isinstance(is_complete, bool)
        except ValueError:
            # ValueError is acceptable for malformed input
            pass

    def test_facts_as_set_or_list(self):
        """Should accept facts as set or list."""
        from mistaber.engine.completeness import CompletenessChecker
        from mistaber.engine.engine import MistaberEngine

        engine = MistaberEngine(ONTOLOGY_PATH)
        checker = CompletenessChecker(engine)

        facts_set = {"is_food(item).", "is_kosher(item)."}
        facts_list = ["is_food(item).", "is_kosher(item)."]

        query = "is_kosher(item)"

        # Both should work
        result1 = checker.check_completeness(query, facts_set)
        result2 = checker.check_completeness(query, facts_list)

        assert result1[0] == result2[0]

    def test_variable_in_query_entity(self):
        """Query with variable should check all entities."""
        from mistaber.engine.completeness import CompletenessChecker
        from mistaber.engine.engine import MistaberEngine

        engine = MistaberEngine(ONTOLOGY_PATH)
        checker = CompletenessChecker(engine)

        facts = {
            "is_food(a).",
            "is_food(b).",
            "is_kosher(a).",
            # is_kosher(b) is missing
        }

        # Query with variable - should check all is_food entities
        query = "is_kosher(X)"
        is_complete, missing = checker.check_completeness(query, facts)

        # Should be incomplete because b is missing is_kosher
        assert is_complete is False
        assert any(mf.entity == "b" for mf in missing)
