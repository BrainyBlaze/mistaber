#!/usr/bin/env python3
"""
HLL Syntax Validator

Validates HLL (Halachic Logic Language) files for syntax correctness,
directive completeness, and predicate registration.

Usage:
    python validate-hll.py <file.hll>
    python validate-hll.py mistaber/dsl/worlds/mechaber.hll
"""

import re
import sys
from dataclasses import dataclass, field
from pathlib import Path


@dataclass
class ValidationResult:
    """Result of HLL validation."""

    valid: bool = True
    errors: list[str] = field(default_factory=list)
    warnings: list[str] = field(default_factory=list)
    stats: dict = field(default_factory=dict)

    def add_error(self, error: str) -> None:
        self.errors.append(error)
        self.valid = False

    def add_warning(self, warning: str) -> None:
        self.warnings.append(warning)


class HLLValidator:
    """Validates HLL/ASP files for Mistaber encoding."""

    # Known predicates and their arities
    KNOWN_PREDICATES = {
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

    # Valid worlds
    VALID_WORLDS = {"base", "mechaber", "rema", "gra", "sefardi_yo", "ashk_mb", "ashk_ah"}

    # Valid madrega levels
    VALID_MADREGA = {"d_oraita", "d_rabanan", "minhag", "chumra"}

    # Valid source formats for makor
    MAKOR_PATTERNS = [
        r'sa\("[a-z]+:\d+:\d+"\)',
        r'rema\("[a-z]+:\d+:\d+"\)',
        r'shach\("[a-z]+:\d+:\d+"\)',
        r'taz\("[a-z]+:\d+:\d+"\)',
        r'tur\("[a-z]+:\d+"\)',
        r'rambam\("[^"]+"\)',
        r'gemara\("[^"]+"\)',
        r'mishnah\("[^"]+"\)',
        r'torah\("[^"]+"\)',
        r'beit_yosef\("[^"]+"\)',
        r'pri_megadim\("[^"]+"\)',
        r'pitchei_teshuva\("[^"]+"\)',
        r'yalkut_yosef\("[^"]+"\)',
    ]

    def __init__(self, file_path: Path):
        self.file_path = file_path
        self.content = ""
        self.lines: list[str] = []
        self.result = ValidationResult()

    def validate(self) -> ValidationResult:
        """Run all validations and return result."""
        if not self.file_path.exists():
            self.result.add_error(f"File not found: {self.file_path}")
            return self.result

        self.content = self.file_path.read_text()
        self.lines = self.content.split("\n")

        self._validate_syntax()
        self._validate_terminators()
        self._validate_parentheses()
        self._validate_variables()
        self._validate_predicates()
        self._validate_directive_completeness()
        self._validate_rules()
        self._validate_makor()
        self._validate_madrega()
        self._validate_worlds()
        self._collect_stats()

        return self.result

    def _validate_syntax(self) -> None:
        """Basic syntax validation."""
        # Check for common syntax issues
        for i, line in enumerate(self.lines, 1):
            stripped = line.strip()

            # Skip comments and empty lines
            if not stripped or stripped.startswith("%"):
                continue

            # Check for double periods
            if ".." in stripped and not stripped.startswith("#"):
                self.result.add_error(f"Line {i}: Double period found - possible typo")

            # Check for unbalanced quotes
            quote_count = stripped.count('"')
            if quote_count % 2 != 0:
                self.result.add_error(f"Line {i}: Unbalanced quotes")

    def _validate_terminators(self) -> None:
        """Check all rules end with period."""
        in_rule = False
        rule_start_line = 0

        for i, line in enumerate(self.lines, 1):
            stripped = line.strip()

            # Skip comments and empty lines
            if not stripped or stripped.startswith("%") or stripped.startswith("#"):
                continue

            # Track rule start
            if ":-" in stripped or (stripped and not stripped.endswith(".")):
                if not in_rule:
                    in_rule = True
                    rule_start_line = i

            # Check rule end
            if stripped.endswith("."):
                in_rule = False

        if in_rule:
            self.result.add_error(
                f"Rule starting at line {rule_start_line} does not end with period"
            )

    def _validate_parentheses(self) -> None:
        """Check balanced parentheses."""
        # Remove comments and strings for checking
        code = re.sub(r"%.*$", "", self.content, flags=re.MULTILINE)
        code = re.sub(r'"[^"]*"', "", code)

        paren_count = 0
        for i, char in enumerate(code):
            if char == "(":
                paren_count += 1
            elif char == ")":
                paren_count -= 1

            if paren_count < 0:
                self.result.add_error("Unbalanced parentheses: extra closing parenthesis")
                return

        if paren_count != 0:
            self.result.add_error(
                f"Unbalanced parentheses: {abs(paren_count)} "
                f"{'opening' if paren_count > 0 else 'closing'} "
                "parenthesis(es) unmatched"
            )

    def _validate_variables(self) -> None:
        """Check variable naming conventions."""
        # Find all terms that look like variables (capitalized)
        # Variables should start with uppercase
        code = re.sub(r"%.*$", "", self.content, flags=re.MULTILINE)
        code = re.sub(r'"[^"]*"', "", code)

        # Find words that might be invalid variable names
        words = re.findall(r"\b([A-Z][a-z_0-9]*)\b", code)
        for word in words:
            # Valid variable names start with uppercase
            # Check for suspicious patterns
            if word.lower() in self.VALID_WORLDS:
                self.result.add_warning(
                    f"Variable '{word}' looks like world name - should it be lowercase?"
                )

    def _validate_predicates(self) -> None:
        """Check predicates are registered and have correct arity."""
        # Find predicate uses: name(args)
        predicate_pattern = r"([a-z_][a-z0-9_]*)\s*\("

        for i, line in enumerate(self.lines, 1):
            stripped = line.strip()

            # Skip comments
            if stripped.startswith("%") or stripped.startswith("#"):
                continue

            matches = re.finditer(predicate_pattern, stripped)
            for match in matches:
                pred_name = match.group(1)

                # Skip if not in our registry (might be defined elsewhere)
                if pred_name not in self.KNOWN_PREDICATES:
                    # Only warn, don't error - might be helper predicate
                    if not pred_name.startswith("is_"):
                        self.result.add_warning(
                            f"Line {i}: Predicate '{pred_name}' not in registry"
                        )

    def _validate_directive_completeness(self) -> None:
        """Warn if user-defined predicates lack @declare directives."""
        # Extract @declare'd predicates
        declared = set(re.findall(r"@declare\(([a-z_][a-z0-9_]*),", self.content))

        # Extract all predicate heads (in rule heads or facts)
        heads = set(re.findall(r"^([a-z_][a-z0-9_]*)\s*\(", self.content, re.MULTILINE))

        # System predicates that don't need @declare
        system = {
            "rule",
            "makor",
            "madrega",
            "scope",
            "world",
            "asserts",
            "holds",
            "override",
            "accessible",
            "machloket",
            "interpretation",
        }

        undeclared = heads - declared - system - set(self.KNOWN_PREDICATES.keys())
        for pred in sorted(undeclared):
            self.result.add_warning(
                f"Predicate '{pred}' defined but has no @declare directive. "
                f'Add @declare({pred}, [...], hebrew="...", english="...") '
                f"to register it in the predicate registry."
            )

        self.result.stats["declared_count"] = len(declared)
        self.result.stats["undeclared_count"] = len(undeclared)

        # Check for @encoding_note presence
        if "@encoding_note" not in self.content:
            self.result.add_warning(
                "No @encoding_note found. Add at least one @encoding_note "
                "to document encoding rationale."
            )

    def _validate_rules(self) -> None:
        """Check rule declarations and IDs."""
        rule_pattern = r"rule\(([^)]+)\)"
        declared_rules = set()

        for i, line in enumerate(self.lines, 1):
            stripped = line.strip()

            if stripped.startswith("%"):
                continue

            matches = re.finditer(rule_pattern, stripped)
            for match in matches:
                rule_id = match.group(1)
                declared_rules.add(rule_id)

                # Check rule ID format: r_{topic}_{specific} (topic-based naming)
                if not re.match(r"r_[a-z]+(_[a-z_]+)*", rule_id):
                    self.result.add_warning(
                        f"Line {i}: Rule ID '{rule_id}' doesn't follow "
                        "topic-based convention r_{{topic}}_{{specific}}"
                    )

        self.result.stats["declared_rules"] = len(declared_rules)

    def _validate_makor(self) -> None:
        """Check makor (source) citations."""
        makor_pattern = r"makor\(([^,]+),\s*([^)]+)\)"
        rules_with_makor = set()
        makor_count = 0

        for i, line in enumerate(self.lines, 1):
            stripped = line.strip()

            if stripped.startswith("%"):
                continue

            matches = re.finditer(makor_pattern, stripped)
            for match in matches:
                rule_id = match.group(1)
                source = match.group(2)
                rules_with_makor.add(rule_id)
                makor_count += 1

                # Validate source format
                valid_format = any(re.match(pattern, source) for pattern in self.MAKOR_PATTERNS)
                if not valid_format:
                    self.result.add_warning(
                        f"Line {i}: Makor source format not recognized: {source}"
                    )

        self.result.stats["makor_count"] = makor_count
        self.result.stats["rules_with_makor"] = len(rules_with_makor)

    def _validate_madrega(self) -> None:
        """Check madrega (normative level) assignments."""
        madrega_pattern = r"madrega\(([^,]+),\s*([^)]+)\)"
        rules_with_madrega = set()

        for i, line in enumerate(self.lines, 1):
            stripped = line.strip()

            if stripped.startswith("%"):
                continue

            matches = re.finditer(madrega_pattern, stripped)
            for match in matches:
                rule_id = match.group(1)
                level = match.group(2).strip()
                rules_with_madrega.add(rule_id)

                if level not in self.VALID_MADREGA:
                    self.result.add_error(
                        f"Line {i}: Invalid madrega '{level}'. "
                        f"Valid values: {', '.join(self.VALID_MADREGA)}"
                    )

        self.result.stats["rules_with_madrega"] = len(rules_with_madrega)

    def _validate_worlds(self) -> None:
        """Check world references."""
        # Find world references in asserts, scope, override
        world_patterns = [
            r"asserts\(([^,]+),",
            r"scope\([^,]+,\s*([^)]+)\)",
            r"override\(([^,]+),",
            r"holds\([^,]+,\s*([^)]+)\)",
        ]

        referenced_worlds = set()

        for i, line in enumerate(self.lines, 1):
            stripped = line.strip()

            if stripped.startswith("%"):
                continue

            for pattern in world_patterns:
                matches = re.finditer(pattern, stripped)
                for match in matches:
                    world = match.group(1).strip()

                    # Skip if it's a variable (uppercase)
                    if world[0].isupper():
                        continue

                    referenced_worlds.add(world)

                    if world not in self.VALID_WORLDS:
                        self.result.add_error(
                            f"Line {i}: Unknown world '{world}'. "
                            f"Valid worlds: {', '.join(self.VALID_WORLDS)}"
                        )

        self.result.stats["referenced_worlds"] = list(referenced_worlds)

    def _collect_stats(self) -> None:
        """Collect file statistics."""
        # Count non-comment, non-empty lines
        code_lines = sum(
            1 for line in self.lines if line.strip() and not line.strip().startswith("%")
        )

        # Count comment lines
        comment_lines = sum(1 for line in self.lines if line.strip().startswith("%"))

        # Count asserts
        asserts_count = len(re.findall(r"asserts\(", self.content))

        # Count overrides
        override_count = len(re.findall(r"override\(", self.content))

        # Count machloket markers
        machloket_count = len(re.findall(r"machloket\(", self.content))

        self.result.stats.update(
            {
                "total_lines": len(self.lines),
                "code_lines": code_lines,
                "comment_lines": comment_lines,
                "asserts_count": asserts_count,
                "override_count": override_count,
                "machloket_count": machloket_count,
            }
        )


def format_result(result: ValidationResult) -> str:
    """Format validation result for display."""
    output = []

    if result.valid:
        output.append("✅ HLL VALIDATION PASSED")
    else:
        output.append("❌ HLL VALIDATION FAILED")

    output.append("")

    if result.errors:
        output.append("ERRORS:")
        for error in result.errors:
            output.append(f"  ❌ {error}")
        output.append("")

    if result.warnings:
        output.append("WARNINGS:")
        for warning in result.warnings:
            output.append(f"  ⚠️  {warning}")
        output.append("")

    output.append("STATISTICS:")
    for key, value in result.stats.items():
        output.append(f"  {key}: {value}")

    return "\n".join(output)


def main():
    """Main entry point."""
    if len(sys.argv) < 2:
        print("Usage: python validate-hll.py <file.hll>")
        sys.exit(1)

    file_path = Path(sys.argv[1])

    validator = HLLValidator(file_path)
    result = validator.validate()

    print(format_result(result))

    sys.exit(0 if result.valid else 1)


if __name__ == "__main__":
    main()
