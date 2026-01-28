#!/usr/bin/env python3
"""
Test Scenario Generator

Generates test scenarios from corpus and encoding artifacts.
Produces YAML test file for behavioral testing.

Usage:
    python generate-tests.py <corpus_file.yaml> <encoding_file.lp> [--output FILE]
    python generate-tests.py corpus-sources-YD-87-3.yaml mistaber/ontology/worlds/mechaber.lp
"""

import argparse
import re
import sys
from dataclasses import dataclass, field
from datetime import datetime
from pathlib import Path

try:
    import yaml
except ImportError:
    print("Error: PyYAML required. Install with: pip install pyyaml")
    sys.exit(1)


@dataclass
class TestScenario:
    """Represents a test scenario."""

    id: str
    type: str
    description: str
    setup: list[str] = field(default_factory=list)
    world: str = "base"
    query: str = ""
    expected: bool = True
    notes: str = ""


class TestGenerator:
    """Generates test scenarios from corpus and encoding."""

    def __init__(self, corpus_path: Path, encoding_path: Path):
        self.corpus_path = corpus_path
        self.encoding_path = encoding_path
        self.corpus: dict = {}
        self.encoding_content: str = ""
        self.scenarios: list[TestScenario] = []

        # Extract siman/seif
        match = re.search(r"YD-(\d+)-(\d+)", str(corpus_path))
        if match:
            self.siman = match.group(1)
            self.seif = match.group(2)
        else:
            self.siman = "XX"
            self.seif = "Y"

    def generate(self) -> dict:
        """Generate test scenarios."""
        self._load_corpus()
        self._load_encoding()

        self._generate_positive_tests()
        self._generate_negative_tests()
        self._generate_edge_cases()
        self._generate_machloket_tests()
        self._generate_inheritance_tests()

        return self._format_output()

    def _load_corpus(self) -> None:
        """Load corpus YAML file."""
        if self.corpus_path.exists():
            self.corpus = yaml.safe_load(self.corpus_path.read_text())
        else:
            self.corpus = {}

    def _load_encoding(self) -> None:
        """Load encoding LP file."""
        if self.encoding_path.exists():
            self.encoding_content = self.encoding_path.read_text()
        else:
            self.encoding_content = ""

    def _generate_positive_tests(self) -> None:
        """Generate positive test scenarios."""
        # Extract asserts from encoding
        asserts = re.findall(r"asserts\((\w+),\s*(\w+)\(([^)]+)\)\)", self.encoding_content)

        for i, (world, predicate, args) in enumerate(asserts[:5], 1):
            # Skip metadata predicates
            if predicate in ["rule", "makor", "madrega", "scope"]:
                continue

            scenario = TestScenario(
                id=f"pos_{self.siman}_{self.seif}_{predicate}_{i:02d}",
                type="positive",
                description=f"Verify {predicate} holds in {world}",
                world=world,
                query=f"holds({predicate}({args}), {world})",
                expected=True,
                notes=f"Tests that {predicate} is asserted in {world} world",
            )

            # Generate setup based on predicate
            scenario.setup = self._generate_setup_for_predicate(predicate, args)

            self.scenarios.append(scenario)

    def _generate_negative_tests(self) -> None:
        """Generate negative test scenarios."""
        # Find overrides - these create negative tests
        overrides = re.findall(r"override\((\w+),\s*(\w+)\(([^)]+)\)", self.encoding_content)

        for i, (world, predicate, args) in enumerate(overrides[:3], 1):
            scenario = TestScenario(
                id=f"neg_{self.siman}_{self.seif}_{predicate}_{i:02d}",
                type="negative",
                description=f"Verify {predicate} does NOT hold in {world} (overridden)",
                world=world,
                query=f"holds({predicate}({args}), {world})",
                expected=False,
                notes=f"Override should prevent {predicate} in {world}",
            )

            scenario.setup = self._generate_setup_for_predicate(predicate, args)
            self.scenarios.append(scenario)

    def _generate_edge_cases(self) -> None:
        """Generate edge case test scenarios."""
        # Empty mixture
        self.scenarios.append(
            TestScenario(
                id=f"edge_{self.siman}_{self.seif}_empty_mixture",
                type="edge_case",
                description="Empty mixture should not trigger any rules",
                setup=["mixture(m_empty)."],
                world="base",
                query="holds(issur(achiila, m_empty, _), base)",
                expected=False,
                notes="No contains/2 means no rule should fire",
            )
        )

        # Single component
        self.scenarios.append(
            TestScenario(
                id=f"edge_{self.siman}_{self.seif}_single_component",
                type="edge_case",
                description="Single component mixture is not basar bechalav",
                setup=[
                    "food(beef). food_type(beef, beheima).",
                    "mixture(m_single). contains(m_single, beef).",
                ],
                world="base",
                query="is_beheima_chalav_mixture(m_single)",
                expected=False,
                notes="Need both meat AND dairy for BB mixture",
            )
        )

        # Unknown food type
        self.scenarios.append(
            TestScenario(
                id=f"edge_{self.siman}_{self.seif}_unknown_type",
                type="edge_case",
                description="Food without type should not match",
                setup=[
                    "food(mystery).",
                    "food(milk). food_type(milk, chalav).",
                    "mixture(m_mystery). contains(m_mystery, mystery). contains(m_mystery, milk).",
                ],
                world="base",
                query="is_beheima_chalav_mixture(m_mystery)",
                expected=False,
                notes="Unknown type cannot be classified as beheima",
            )
        )

    def _generate_machloket_tests(self) -> None:
        """Generate machloket test scenarios."""
        # Find machloket markers
        machlokets = re.findall(r"machloket\((\w+),\s*(\w+),\s*(\w+)", self.encoding_content)

        for topic, auth_a, auth_b in machlokets:
            # Test authority A position
            self.scenarios.append(
                TestScenario(
                    id=f"mach_{self.siman}_{self.seif}_{topic}_{auth_a}",
                    type="machloket",
                    description=f"Verify {auth_a}'s position on {topic}",
                    setup=self._generate_machloket_setup(topic),
                    world=auth_a,
                    query=f"machloket({topic}, {auth_a}, {auth_b}, _)",
                    expected=True,
                    notes=f"Machloket marker should exist for {topic}",
                )
            )

    def _generate_inheritance_tests(self) -> None:
        """Generate world inheritance test scenarios."""
        # Test mechaber -> sefardi_yo inheritance
        if "mechaber" in self.encoding_content:
            self.scenarios.append(
                TestScenario(
                    id=f"inherit_{self.siman}_{self.seif}_sefardi_yo",
                    type="inheritance",
                    description="Sefardi_yo inherits from mechaber",
                    setup=self._get_common_setup(),
                    world="sefardi_yo",
                    query="accessible(mechaber, sefardi_yo)",
                    expected=True,
                    notes="World inheritance should be respected",
                )
            )

        # Test rema -> ashk_mb inheritance
        if "rema" in self.encoding_content:
            self.scenarios.append(
                TestScenario(
                    id=f"inherit_{self.siman}_{self.seif}_ashk_mb",
                    type="inheritance",
                    description="Ashk_mb inherits from rema",
                    setup=self._get_common_setup(),
                    world="ashk_mb",
                    query="accessible(rema, ashk_mb)",
                    expected=True,
                    notes="World inheritance should be respected",
                )
            )

    def _generate_setup_for_predicate(self, predicate: str, args: str) -> list[str]:
        """Generate setup facts for a predicate test."""
        setup = []

        # Parse args to find variables
        arg_list = [a.strip() for a in args.split(",")]

        for arg in arg_list:
            # If it looks like a mixture variable
            if arg.startswith("M") or arg.startswith("m"):
                setup.extend(self._get_mixture_setup(arg.lower() if arg[0].isupper() else arg))
            elif arg == "_":
                continue  # Wildcard, no setup needed

        return setup if setup else self._get_common_setup()

    def _generate_machloket_setup(self, topic: str) -> list[str]:
        """Generate setup for machloket test."""
        if "dag" in topic or "chalav" in topic:
            return [
                "food(salmon). food_type(salmon, dag).",
                "food(milk). food_type(milk, chalav).",
                "mixture(m1). contains(m1, salmon). contains(m1, milk).",
            ]
        else:
            return self._get_common_setup()

    def _get_mixture_setup(self, var_name: str = "m1") -> list[str]:
        """Get standard mixture setup."""
        return [
            "food(beef). food_type(beef, beheima).",
            "food(milk). food_type(milk, chalav).",
            f"mixture({var_name}). contains({var_name}, beef). contains({var_name}, milk).",
        ]

    def _get_common_setup(self) -> list[str]:
        """Get common test setup."""
        return [
            "food(beef). food_type(beef, beheima).",
            "food(chicken). food_type(chicken, of).",
            "food(salmon). food_type(salmon, dag).",
            "food(milk). food_type(milk, chalav).",
        ]

    def _format_output(self) -> dict:
        """Format scenarios as YAML structure."""
        output = {
            "schema_version": "1.0",
            "reference": f"YD:{self.siman}:{self.seif}",
            "generated_at": datetime.now().isoformat(),
            "common_setup": {"foods": self._get_common_setup()},
            "positive_tests": [],
            "negative_tests": [],
            "edge_cases": [],
            "machloket_tests": [],
            "inheritance_tests": [],
        }

        for scenario in self.scenarios:
            test_entry = {
                "id": scenario.id,
                "description": scenario.description,
                "setup": scenario.setup,
                "world": scenario.world,
                "query": scenario.query,
                "expected": scenario.expected,
                "notes": scenario.notes,
            }

            if scenario.type == "positive":
                output["positive_tests"].append(test_entry)
            elif scenario.type == "negative":
                output["negative_tests"].append(test_entry)
            elif scenario.type == "edge_case":
                output["edge_cases"].append(test_entry)
            elif scenario.type == "machloket":
                output["machloket_tests"].append(test_entry)
            elif scenario.type == "inheritance":
                output["inheritance_tests"].append(test_entry)

        return output


def main():
    parser = argparse.ArgumentParser(description="Generate test scenarios")
    parser.add_argument("corpus_file", type=Path, help="Corpus YAML file")
    parser.add_argument("encoding_file", type=Path, help="Encoding LP file")
    parser.add_argument("--output", "-o", type=Path, help="Output YAML file")

    args = parser.parse_args()

    generator = TestGenerator(args.corpus_file, args.encoding_file)
    output = generator.generate()

    yaml_output = yaml.dump(output, default_flow_style=False, allow_unicode=True, sort_keys=False)

    if args.output:
        args.output.write_text(yaml_output)
        print(f"Test scenarios written to: {args.output}")
    else:
        print(yaml_output)

    # Summary
    total = (
        len(output["positive_tests"])
        + len(output["negative_tests"])
        + len(output["edge_cases"])
        + len(output["machloket_tests"])
        + len(output["inheritance_tests"])
    )
    print(f"\nGenerated {total} test scenarios:", file=sys.stderr)
    print(f"  Positive: {len(output['positive_tests'])}", file=sys.stderr)
    print(f"  Negative: {len(output['negative_tests'])}", file=sys.stderr)
    print(f"  Edge cases: {len(output['edge_cases'])}", file=sys.stderr)
    print(f"  Machloket: {len(output['machloket_tests'])}", file=sys.stderr)
    print(f"  Inheritance: {len(output['inheritance_tests'])}", file=sys.stderr)


if __name__ == "__main__":
    main()
