#!/usr/bin/env python3
"""
Predicate Checker

Analyzes HLL files for predicate usage and validates against the registry.
Produces a report of all predicates used, their arities, and registration status.

Usage:
    python check-predicates.py <file.lp>
    python check-predicates.py mistaber/ontology/worlds/mechaber.lp
"""

import re
import sys
from pathlib import Path
from collections import defaultdict
from dataclasses import dataclass, field


@dataclass
class PredicateUsage:
    """Track predicate usage."""
    name: str
    arity: int
    count: int = 0
    lines: list[int] = field(default_factory=list)
    registered: bool = False
    expected_arity: int | None = None


class PredicateChecker:
    """Checks predicate usage in HLL files."""

    # Known predicates and their arities
    PREDICATE_REGISTRY = {
        # Normative
        "issur": 3,
        "heter": 2,
        "chiyuv": 3,
        "sakana": 1,
        "no_sakana": 1,
        # Definitional
        "food": 1,
        "food_type": 2,
        "mixture": 1,
        "contains": 2,
        "is_beheima": 1,
        "is_chaya": 1,
        "is_of": 1,
        "is_dag": 1,
        "is_chalav": 1,
        "is_basar": 1,
        "is_treifa": 1,
        "is_neveila": 1,
        "is_kosher": 1,
        "is_beheima_chalav_mixture": 1,
        "is_of_chalav_mixture": 1,
        "is_dag_chalav_mixture": 1,
        "no_bb_issur": 1,
        # Nullification
        "batel_b_shishim": 1,
        "batel_b_rov": 1,
        "lo_batel": 1,
        # Context
        "context": 1,
        "safek": 2,
        "safek_resolution": 3,
        "sakana_applies": 1,
        # Metadata
        "rule": 1,
        "makor": 2,
        "madrega": 2,
        "scope": 2,
        # World
        "world": 1,
        "accessible": 2,
        "asserts": 2,
        "holds": 2,
        "override": 3,
        # Machloket
        "machloket": 4,
    }

    def __init__(self, file_path: Path):
        self.file_path = file_path
        self.content = ""
        self.lines: list[str] = []
        self.predicates: dict[tuple[str, int], PredicateUsage] = {}

    def analyze(self) -> dict:
        """Analyze predicate usage and return report."""
        if not self.file_path.exists():
            return {"error": f"File not found: {self.file_path}"}

        self.content = self.file_path.read_text()
        self.lines = self.content.split("\n")

        self._find_predicates()
        self._check_registration()

        return self._generate_report()

    def _find_predicates(self) -> None:
        """Find all predicate uses in the file."""
        # Pattern to match predicates: name(arg1, arg2, ...)
        # We need to handle nested predicates
        predicate_pattern = r'([a-z_][a-z0-9_]*)\s*\('

        for line_num, line in enumerate(self.lines, 1):
            stripped = line.strip()

            # Skip comments and directives
            if stripped.startswith("%") or stripped.startswith("#"):
                continue

            # Find all predicate occurrences
            matches = list(re.finditer(predicate_pattern, stripped))

            for match in matches:
                pred_name = match.group(1)
                start_pos = match.end() - 1  # Position of opening paren

                # Count arity by finding matching closing paren
                arity = self._count_arity(stripped, start_pos)

                if arity is not None:
                    key = (pred_name, arity)
                    if key not in self.predicates:
                        self.predicates[key] = PredicateUsage(
                            name=pred_name,
                            arity=arity
                        )
                    self.predicates[key].count += 1
                    self.predicates[key].lines.append(line_num)

    def _count_arity(self, line: str, start_pos: int) -> int | None:
        """Count arity by finding arguments within parentheses."""
        if start_pos >= len(line) or line[start_pos] != "(":
            return None

        depth = 0
        comma_count = 0
        in_string = False

        for i in range(start_pos, len(line)):
            char = line[i]

            if char == '"' and (i == 0 or line[i-1] != '\\'):
                in_string = not in_string
                continue

            if in_string:
                continue

            if char == "(":
                depth += 1
            elif char == ")":
                depth -= 1
                if depth == 0:
                    # Found matching close
                    # Check if any content between parens
                    inner = line[start_pos+1:i].strip()
                    if not inner:
                        return 0
                    return comma_count + 1
            elif char == "," and depth == 1:
                comma_count += 1

        return None  # Unbalanced

    def _check_registration(self) -> None:
        """Check if predicates are registered."""
        for (name, arity), usage in self.predicates.items():
            if name in self.PREDICATE_REGISTRY:
                usage.registered = True
                usage.expected_arity = self.PREDICATE_REGISTRY[name]

                # Check arity match
                if arity != usage.expected_arity:
                    usage.registered = False  # Wrong arity

    def _generate_report(self) -> dict:
        """Generate predicate usage report."""
        registered = []
        unregistered = []
        arity_mismatch = []

        for (name, arity), usage in sorted(self.predicates.items()):
            entry = {
                "name": name,
                "arity": arity,
                "count": usage.count,
                "lines": usage.lines[:5],  # First 5 occurrences
                "more_lines": len(usage.lines) > 5,
            }

            if usage.registered and arity == usage.expected_arity:
                registered.append(entry)
            elif name in self.PREDICATE_REGISTRY:
                entry["expected_arity"] = usage.expected_arity
                arity_mismatch.append(entry)
            else:
                unregistered.append(entry)

        return {
            "file": str(self.file_path),
            "total_predicates": len(self.predicates),
            "registered": registered,
            "unregistered": unregistered,
            "arity_mismatch": arity_mismatch,
            "summary": {
                "registered_count": len(registered),
                "unregistered_count": len(unregistered),
                "arity_mismatch_count": len(arity_mismatch),
            }
        }


def format_report(report: dict) -> str:
    """Format report for display."""
    output = []

    output.append(f"PREDICATE USAGE REPORT: {report['file']}")
    output.append("=" * 60)
    output.append("")

    # Summary
    summary = report["summary"]
    output.append("SUMMARY:")
    output.append(f"  Total unique predicates: {report['total_predicates']}")
    output.append(f"  Registered: {summary['registered_count']}")
    output.append(f"  Unregistered: {summary['unregistered_count']}")
    output.append(f"  Arity mismatch: {summary['arity_mismatch_count']}")
    output.append("")

    # Registered predicates
    if report["registered"]:
        output.append("REGISTERED PREDICATES:")
        for pred in report["registered"]:
            lines_str = ", ".join(str(l) for l in pred["lines"])
            more = "..." if pred["more_lines"] else ""
            output.append(
                f"  ✅ {pred['name']}/{pred['arity']} "
                f"(used {pred['count']}x, lines: {lines_str}{more})"
            )
        output.append("")

    # Unregistered predicates
    if report["unregistered"]:
        output.append("UNREGISTERED PREDICATES:")
        for pred in report["unregistered"]:
            lines_str = ", ".join(str(l) for l in pred["lines"])
            more = "..." if pred["more_lines"] else ""
            output.append(
                f"  ⚠️  {pred['name']}/{pred['arity']} "
                f"(used {pred['count']}x, lines: {lines_str}{more})"
            )
        output.append("")

    # Arity mismatches
    if report["arity_mismatch"]:
        output.append("ARITY MISMATCHES:")
        for pred in report["arity_mismatch"]:
            output.append(
                f"  ❌ {pred['name']}/{pred['arity']} "
                f"(expected arity: {pred['expected_arity']}, "
                f"used {pred['count']}x)"
            )
        output.append("")

    # Overall status
    if summary["unregistered_count"] == 0 and summary["arity_mismatch_count"] == 0:
        output.append("✅ All predicates are correctly registered")
    else:
        if summary["unregistered_count"] > 0:
            output.append(
                f"⚠️  {summary['unregistered_count']} unregistered predicate(s) - "
                "may need to be added to registry"
            )
        if summary["arity_mismatch_count"] > 0:
            output.append(
                f"❌ {summary['arity_mismatch_count']} arity mismatch(es) - "
                "MUST be fixed"
            )

    return "\n".join(output)


def main():
    """Main entry point."""
    if len(sys.argv) < 2:
        print("Usage: python check-predicates.py <file.lp>")
        sys.exit(1)

    file_path = Path(sys.argv[1])

    checker = PredicateChecker(file_path)
    report = checker.analyze()

    if "error" in report:
        print(f"Error: {report['error']}")
        sys.exit(1)

    print(format_report(report))

    # Exit with error if arity mismatches
    if report["summary"]["arity_mismatch_count"] > 0:
        sys.exit(1)

    sys.exit(0)


if __name__ == "__main__":
    main()
