"""Test service for discovering and executing behavioral tests.

This service provides:
- Test discovery from test files
- Test execution via HsrsEngine
- Auto-diagnosis for failures
"""

import logging
from pathlib import Path
from typing import Any, Dict, List, Optional

import yaml

from mistaber.engine import HsrsEngine

logger = logging.getLogger(__name__)


class TestService:
    """Service for running behavioral tests."""

    def __init__(self, engine: HsrsEngine, test_path: Optional[Path] = None):
        """Initialize test service.

        Args:
            engine: HsrsEngine instance
            test_path: Path to test scenarios (default: tests/integration/gold_scenarios)
        """
        self._engine = engine
        # Default to project tests directory
        project_root = Path(__file__).parent.parent.parent.parent
        self._test_path = test_path or project_root / "tests" / "integration" / "gold_scenarios"

    def discover_tests(self, reference: Optional[str] = None) -> List[Dict[str, Any]]:
        """Discover available tests.

        Args:
            reference: Optional reference to filter tests (e.g., 'yd_87')

        Returns:
            List of test case dicts
        """
        tests = []

        # Try to load from YAML files first
        if self._test_path.exists():
            tests = self._load_yaml_tests(reference)

        # Add builtin tests if no YAML tests found or reference matches 'all'
        if not tests or reference == "all":
            builtin = self._get_builtin_tests(reference)
            if reference == "all":
                tests.extend(builtin)
            elif not tests:
                tests = builtin

        return tests

    def _load_yaml_tests(self, reference: Optional[str]) -> List[Dict[str, Any]]:
        """Load tests from YAML files."""
        tests = []

        for yaml_file in self._test_path.glob("*.yaml"):
            try:
                with open(yaml_file, "r", encoding="utf-8") as f:
                    data = yaml.safe_load(f)

                if not data:
                    continue

                # Support both formats: {tests: [...]} and direct list
                test_list = data.get("tests", []) if isinstance(data, dict) else data
                if not isinstance(test_list, list):
                    continue

                for idx, test in enumerate(test_list):
                    if not isinstance(test, dict):
                        continue

                    test_ref = test.get("reference", yaml_file.stem)
                    if reference and reference not in test_ref and test_ref != "all":
                        continue

                    tests.append({
                        "id": f"{yaml_file.stem}_{test.get('id', idx)}",
                        "name": test.get("name", f"Test {idx + 1}"),
                        "category": test.get("category", "positive"),
                        "setup_facts": test.get("facts", test.get("setup_facts", [])),
                        "query": test.get("query", ""),
                        "expected": test.get("expected", {}),
                        "world": test.get("world", "base"),
                        "reference": test_ref,
                    })

            except Exception as e:
                logger.warning(f"Failed to load test file {yaml_file}: {e}")

        return tests

    def run_test(self, test: Dict[str, Any]) -> Dict[str, Any]:
        """Run a single test case.

        Args:
            test: Test case dict

        Returns:
            Test result dict
        """
        try:
            # Build scenario from setup facts
            setup_facts = test.get("setup_facts", [])
            scenario = "\n".join(setup_facts) if isinstance(setup_facts, list) else str(setup_facts)
            query = test.get("query", "")
            world = test.get("world", "base")
            expected = test.get("expected", {})

            # Run analysis with the scenario (skip if no setup facts)
            atoms: list = []
            if scenario.strip():
                try:
                    result = self._engine.analyze(scenario, world=world)
                    atoms = result.get("atoms", [])
                except Exception as e:
                    logger.warning(f"Analyze failed for test {test.get('id')}: {e}")
                    atoms = []

            # Initialize result tracking
            passed = True
            actual: Dict[str, Any] = {"atoms": atoms, "query_matches": []}

            # Check expected holds
            if "holds" in expected:
                expected_holds = expected["holds"]
                if isinstance(expected_holds, list):
                    for atom in expected_holds:
                        if atom not in atoms:
                            passed = False
                            break
                elif isinstance(expected_holds, str):
                    if expected_holds not in atoms:
                        passed = False

            # Check expected not_holds
            if "not_holds" in expected:
                expected_not_holds = expected["not_holds"]
                if isinstance(expected_not_holds, list):
                    for atom in expected_not_holds:
                        if atom in atoms:
                            passed = False
                            break
                elif isinstance(expected_not_holds, str):
                    if expected_not_holds in atoms:
                        passed = False

            # Query-based check
            if query:
                try:
                    query_result = self._engine.query(query)
                    actual["query_matches"] = query_result

                    if "count" in expected:
                        if len(query_result) != expected["count"]:
                            passed = False
                except Exception as e:
                    logger.warning(f"Query execution failed: {e}")
                    actual["query_error"] = str(e)
                    passed = False

            # Generate diagnosis for failures
            diagnosis = None
            derivation = None
            if not passed:
                diagnosis = self._diagnose_failure(test, actual, expected)

                # Try to get derivation for debugging
                if actual.get("query_matches"):
                    derivation = self._get_failure_derivation(
                        query, actual["query_matches"], world, scenario
                    )

            return {
                "test_id": test["id"],
                "passed": passed,
                "expected": expected,
                "actual": actual,
                "diagnosis": diagnosis,
                "derivation": derivation,
            }

        except Exception as e:
            logger.exception(f"Test execution failed: {e}")
            return {
                "test_id": test.get("id", "unknown"),
                "passed": False,
                "expected": test.get("expected", {}),
                "actual": {"error": str(e)},
                "diagnosis": f"Test execution error: {e}",
                "derivation": None,
            }

    def run_suite(self, reference: Optional[str] = None) -> Dict[str, Any]:
        """Run all tests for a reference.

        Args:
            reference: Optional reference filter

        Returns:
            Suite results dict
        """
        tests = self.discover_tests(reference)
        results = []
        passed = 0
        failed = 0
        skipped = 0

        for test in tests:
            result = self.run_test(test)
            results.append(result)

            if result["passed"]:
                passed += 1
            else:
                failed += 1

        total = len(tests)
        pass_rate = (passed / total * 100) if total > 0 else 0

        return {
            "total": total,
            "passed": passed,
            "failed": failed,
            "skipped": skipped,
            "results": results,
            "pass_rate": round(pass_rate, 1),
        }

    def _diagnose_failure(
        self, test: Dict[str, Any], actual: Dict[str, Any], expected: Dict[str, Any]
    ) -> str:
        """Generate human-readable diagnosis for test failure."""
        diagnosis_parts = []

        # Check missing expected atoms
        if "holds" in expected:
            expected_holds = expected["holds"]
            if isinstance(expected_holds, str):
                expected_holds = [expected_holds]
            actual_atoms = actual.get("atoms", [])
            missing = [a for a in expected_holds if a not in actual_atoms]
            if missing:
                diagnosis_parts.append(f"Missing expected atoms: {', '.join(missing)}")

        # Check unexpected atoms
        if "not_holds" in expected:
            expected_not_holds = expected["not_holds"]
            if isinstance(expected_not_holds, str):
                expected_not_holds = [expected_not_holds]
            actual_atoms = actual.get("atoms", [])
            unexpected = [a for a in expected_not_holds if a in actual_atoms]
            if unexpected:
                diagnosis_parts.append(f"Unexpected atoms present: {', '.join(unexpected)}")

        # Check count mismatch
        if "count" in expected:
            actual_count = len(actual.get("query_matches", []))
            if actual_count != expected["count"]:
                diagnosis_parts.append(
                    f"Expected {expected['count']} matches, got {actual_count}"
                )

        # Check for execution error
        if "error" in actual:
            diagnosis_parts.append(f"Execution error: {actual['error']}")

        if "query_error" in actual:
            diagnosis_parts.append(f"Query error: {actual['query_error']}")

        if not diagnosis_parts:
            diagnosis_parts.append("Unknown failure - check test configuration")

        return "; ".join(diagnosis_parts)

    def _get_failure_derivation(
        self,
        query: str,
        matches: List[Dict[str, Any]],
        world: str,
        scenario: str,
    ) -> Optional[Dict[str, Any]]:
        """Try to get derivation tree for failure analysis."""
        if not matches:
            return None

        try:
            # Get first match and build ground atom
            first_match = matches[0]
            if first_match:
                # Simple substitution - replace variables with values
                ground_atom = query
                for var, val in first_match.items():
                    ground_atom = ground_atom.replace(var, str(val))

                explain_result = self._engine.explain(
                    ground_atom, world=world, additional_facts=scenario
                )
                return explain_result.get("tree")
        except Exception as e:
            logger.debug(f"Failed to get derivation: {e}")

        return None

    def _get_builtin_tests(self, reference: Optional[str] = None) -> List[Dict[str, Any]]:
        """Get builtin tests when no YAML files exist."""
        builtin = [
            {
                "id": "builtin_worlds_exist",
                "name": "All 7 worlds exist",
                "category": "positive",
                "setup_facts": [],
                "query": "world(X)",
                "expected": {"count": 7},
                "world": "base",
                "reference": "all",
            },
            {
                "id": "builtin_base_root",
                "name": "Base world has no parent",
                "category": "positive",
                "setup_facts": [],
                "query": "accessible(base, P)",
                "expected": {"count": 0},
                "world": "base",
                "reference": "all",
            },
            {
                "id": "builtin_mechaber_inherits",
                "name": "Mechaber inherits from base",
                "category": "inheritance",
                "setup_facts": [],
                "query": "accessible(mechaber, P)",
                "expected": {"count": 1},
                "world": "base",
                "reference": "all",
            },
            {
                "id": "builtin_rema_inherits",
                "name": "Rema inherits from mechaber",
                "category": "inheritance",
                "setup_facts": [],
                "query": "accessible(rema, P)",
                "expected": {"count": 1},
                "world": "base",
                "reference": "all",
            },
            {
                "id": "builtin_worlds_have_names",
                "name": "World names are defined",
                "category": "positive",
                "setup_facts": [],
                "query": "world_name(W, N)",
                "expected": {"count": 7},
                "world": "base",
                "reference": "all",
            },
        ]

        if reference and reference != "all":
            return [
                t for t in builtin
                if reference in t.get("reference", "all") or t["reference"] == "all"
            ]
        return builtin
