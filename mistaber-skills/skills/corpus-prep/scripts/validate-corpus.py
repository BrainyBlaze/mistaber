#!/usr/bin/env python3
"""
Validate corpus YAML structure for Mistaber encoding pipeline.

This script validates that a corpus preparation YAML file:
1. Contains all required fields
2. Has valid structure for each section
3. References are properly formatted
4. Statements are correctly classified
5. Machloket entries are complete
6. Source chain is logged

Usage:
    python validate-corpus.py corpus-sources-YD-88-1.yaml
    python validate-corpus.py --strict corpus-sources-YD-88-1.yaml
"""

import argparse
import sys
from pathlib import Path
from typing import Any

try:
    import yaml
except ImportError:
    print("Error: PyYAML required. Install with: pip install pyyaml", file=sys.stderr)
    sys.exit(1)


class CorpusValidator:
    """Validates corpus YAML files against the Mistaber schema."""

    REQUIRED_TOP_LEVEL = [
        "reference",
        "fetched_at",
        "primary",
        "statements",
        "commentaries",
        "derivation_chain",
    ]

    OPTIONAL_TOP_LEVEL = [
        "complexity_score",
        "machloket",
        "semantic_enrichment",
        "gap_analysis",
        "questions",
        "encoding_plan",
        "source_chain_log",
    ]

    STATEMENT_TYPES = [
        "DEFINITION",
        "ISSUR",
        "ISSUR_SAKANA",
        "HETER",
        "CHIYUV",
        "RESHUT",
        "CONDITION",
        "EXCEPTION",
    ]

    COMMENTARY_TYPES = [
        "CLARIFICATION",
        "QUALIFICATION",
        "EXTENSION",
        "DISPUTE",
        "PRACTICAL",
        "SOURCING",
        "STRINGENCY",
        "LENIENCY",
    ]

    def __init__(self, strict: bool = False):
        self.strict = strict
        self.errors: list[str] = []
        self.warnings: list[str] = []

    def validate(self, corpus: dict[str, Any]) -> bool:
        """Validate the corpus structure."""
        self.errors = []
        self.warnings = []

        self._validate_top_level(corpus)
        self._validate_reference(corpus)
        self._validate_primary(corpus)
        self._validate_statements(corpus)
        self._validate_commentaries(corpus)
        self._validate_derivation_chain(corpus)

        if "machloket" in corpus:
            self._validate_machloket(corpus)

        if "gap_analysis" in corpus:
            self._validate_gap_analysis(corpus)

        if "questions" in corpus:
            self._validate_questions(corpus)

        if "source_chain_log" in corpus:
            self._validate_source_chain_log(corpus)

        return len(self.errors) == 0

    def _validate_top_level(self, corpus: dict[str, Any]) -> None:
        """Validate top-level required fields exist."""
        for field in self.REQUIRED_TOP_LEVEL:
            if field not in corpus:
                self.errors.append(f"Missing required top-level field: {field}")

        unknown_fields = set(corpus.keys()) - set(
            self.REQUIRED_TOP_LEVEL + self.OPTIONAL_TOP_LEVEL
        )
        if unknown_fields:
            self.warnings.append(f"Unknown top-level fields: {unknown_fields}")

    def _validate_reference(self, corpus: dict[str, Any]) -> None:
        """Validate reference format."""
        ref = corpus.get("reference", "")
        if not ref:
            return

        # Expected format: "YD:XX:Y" or similar
        parts = ref.split(":")
        if len(parts) < 2:
            self.warnings.append(
                f"Reference format may be non-standard: {ref}. "
                "Expected format like 'YD:88:1'"
            )

    def _validate_primary(self, corpus: dict[str, Any]) -> None:
        """Validate primary source section."""
        primary = corpus.get("primary", {})
        if not primary:
            return

        if "hebrew" not in primary:
            self.errors.append("Primary section missing 'hebrew' field")

        if "english" not in primary:
            self.errors.append("Primary section missing 'english' field")

        if self.strict and "translations" not in primary:
            self.warnings.append(
                "Primary section missing 'translations' array for multiple versions"
            )

    def _validate_statements(self, corpus: dict[str, Any]) -> None:
        """Validate statements array."""
        statements = corpus.get("statements", [])
        if not statements:
            self.errors.append("Statements array is empty")
            return

        seen_ids: set[str] = set()
        for i, stmt in enumerate(statements):
            self._validate_statement(stmt, i, seen_ids)

    def _validate_statement(
        self, stmt: dict[str, Any], index: int, seen_ids: set[str]
    ) -> None:
        """Validate individual statement."""
        prefix = f"Statement [{index}]"

        # Check required fields
        if "id" not in stmt:
            self.errors.append(f"{prefix}: Missing 'id' field")
        else:
            stmt_id = stmt["id"]
            if stmt_id in seen_ids:
                self.errors.append(f"{prefix}: Duplicate statement id '{stmt_id}'")
            seen_ids.add(stmt_id)

        if "type" not in stmt:
            self.errors.append(f"{prefix}: Missing 'type' field")
        elif stmt["type"] not in self.STATEMENT_TYPES:
            self.warnings.append(
                f"{prefix}: Unknown statement type '{stmt['type']}'. "
                f"Expected one of: {self.STATEMENT_TYPES}"
            )

        if "text_he" not in stmt and "text_en" not in stmt:
            self.errors.append(f"{prefix}: Must have 'text_he' or 'text_en'")

    def _validate_commentaries(self, corpus: dict[str, Any]) -> None:
        """Validate commentaries section."""
        commentaries = corpus.get("commentaries", {})
        if not commentaries:
            self.warnings.append("Commentaries section is empty")
            return

        # Check for TIER 1 commentators
        tier1 = ["shach", "taz"]
        for commentator in tier1:
            if commentator not in commentaries:
                self.warnings.append(
                    f"TIER 1 commentator '{commentator}' not in commentaries"
                )

        for name, entries in commentaries.items():
            if not isinstance(entries, list):
                self.errors.append(
                    f"Commentary '{name}' should be a list of entries"
                )
                continue

            for i, entry in enumerate(entries):
                self._validate_commentary_entry(entry, name, i)

    def _validate_commentary_entry(
        self, entry: dict[str, Any], name: str, index: int
    ) -> None:
        """Validate individual commentary entry."""
        prefix = f"Commentary {name}[{index}]"

        if "type" not in entry:
            self.errors.append(f"{prefix}: Missing 'type' field")
        elif entry["type"] not in self.COMMENTARY_TYPES:
            self.warnings.append(
                f"{prefix}: Unknown type '{entry['type']}'. "
                f"Expected one of: {self.COMMENTARY_TYPES}"
            )

        if "affects_rules" not in entry:
            self.warnings.append(f"{prefix}: Missing 'affects_rules' field")

    def _validate_derivation_chain(self, corpus: dict[str, Any]) -> None:
        """Validate derivation chain."""
        chain = corpus.get("derivation_chain", [])
        if not chain:
            self.errors.append("Derivation chain is empty")
            return

        has_terminus = False
        levels_seen: set[int] = set()

        for i, entry in enumerate(chain):
            prefix = f"Derivation chain [{i}]"

            if "level" not in entry:
                self.errors.append(f"{prefix}: Missing 'level' field")
            else:
                levels_seen.add(entry["level"])

            if "source" not in entry:
                self.errors.append(f"{prefix}: Missing 'source' field")

            if "ref" not in entry:
                self.errors.append(f"{prefix}: Missing 'ref' field")

            if entry.get("terminus"):
                has_terminus = True
                if "type" not in entry:
                    self.warnings.append(
                        f"{prefix}: Terminus entry should have 'type' "
                        "(e.g., 'torah', 'mishnah', 'takana')"
                    )

        if not has_terminus:
            self.warnings.append(
                "Derivation chain has no terminus entry. "
                "Chain should reach Torah, Mishnah, or explicit rabbinic source."
            )

        if 0 not in levels_seen:
            self.errors.append("Derivation chain missing level 0 (SA source)")

    def _validate_machloket(self, corpus: dict[str, Any]) -> None:
        """Validate machloket entries."""
        machloket = corpus.get("machloket", [])

        seen_ids: set[str] = set()
        for i, entry in enumerate(machloket):
            prefix = f"Machloket [{i}]"

            if "id" not in entry:
                self.errors.append(f"{prefix}: Missing 'id' field")
            else:
                if entry["id"] in seen_ids:
                    self.errors.append(
                        f"{prefix}: Duplicate machloket id '{entry['id']}'"
                    )
                seen_ids.add(entry["id"])

            if "topic" not in entry:
                self.errors.append(f"{prefix}: Missing 'topic' field")

            for pos in ["position_a", "position_b"]:
                if pos not in entry:
                    self.errors.append(f"{prefix}: Missing '{pos}' field")
                else:
                    position = entry[pos]
                    if "authority" not in position:
                        self.errors.append(
                            f"{prefix}.{pos}: Missing 'authority' field"
                        )
                    if "ruling" not in position:
                        self.errors.append(
                            f"{prefix}.{pos}: Missing 'ruling' field"
                        )

    def _validate_gap_analysis(self, corpus: dict[str, Any]) -> None:
        """Validate gap analysis section."""
        gap = corpus.get("gap_analysis", {})

        if "ontology_coverage" in gap:
            coverage = gap["ontology_coverage"]
            if "existing_predicates" not in coverage:
                self.warnings.append(
                    "Gap analysis: ontology_coverage missing 'existing_predicates'"
                )

        if "world_coverage" in gap:
            coverage = gap["world_coverage"]
            if "existing_worlds" not in coverage:
                self.warnings.append(
                    "Gap analysis: world_coverage missing 'existing_worlds'"
                )

    def _validate_questions(self, corpus: dict[str, Any]) -> None:
        """Validate questions for human review."""
        questions = corpus.get("questions", [])

        seen_ids: set[str] = set()
        for i, q in enumerate(questions):
            prefix = f"Question [{i}]"

            if "id" not in q:
                self.errors.append(f"{prefix}: Missing 'id' field")
            else:
                if q["id"] in seen_ids:
                    self.errors.append(f"{prefix}: Duplicate question id '{q['id']}'")
                seen_ids.add(q["id"])

            if "question" not in q:
                self.errors.append(f"{prefix}: Missing 'question' field")

            if "type" not in q:
                self.warnings.append(f"{prefix}: Missing 'type' field")

            if "options" not in q:
                self.warnings.append(f"{prefix}: Missing 'options' for human selection")

    def _validate_source_chain_log(self, corpus: dict[str, Any]) -> None:
        """Validate source chain log."""
        log = corpus.get("source_chain_log", [])

        for i, entry in enumerate(log):
            prefix = f"Source chain log [{i}]"

            if "tool" not in entry:
                self.errors.append(f"{prefix}: Missing 'tool' field")

            if "timestamp" not in entry:
                self.warnings.append(f"{prefix}: Missing 'timestamp' field")

            if "success" not in entry:
                self.warnings.append(f"{prefix}: Missing 'success' field")


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Validate corpus YAML for Mistaber encoding pipeline"
    )
    parser.add_argument("file", help="Path to corpus YAML file")
    parser.add_argument(
        "--strict",
        action="store_true",
        help="Enable strict validation with additional checks",
    )
    parser.add_argument(
        "--quiet", "-q", action="store_true", help="Only show errors, not warnings"
    )

    args = parser.parse_args()

    file_path = Path(args.file)
    if not file_path.exists():
        print(f"Error: File not found: {file_path}", file=sys.stderr)
        return 1

    try:
        with open(file_path, "r", encoding="utf-8") as f:
            corpus = yaml.safe_load(f)
    except yaml.YAMLError as e:
        print(f"Error: Invalid YAML: {e}", file=sys.stderr)
        return 1

    if not isinstance(corpus, dict):
        print("Error: Corpus must be a YAML mapping (dictionary)", file=sys.stderr)
        return 1

    validator = CorpusValidator(strict=args.strict)
    is_valid = validator.validate(corpus)

    # Print results
    if validator.errors:
        print("\n❌ ERRORS:")
        for error in validator.errors:
            print(f"  • {error}")

    if validator.warnings and not args.quiet:
        print("\n⚠️  WARNINGS:")
        for warning in validator.warnings:
            print(f"  • {warning}")

    if is_valid:
        print(f"\n✅ Corpus validation PASSED: {file_path.name}")
        if validator.warnings:
            print(f"   ({len(validator.warnings)} warnings)")
        return 0
    else:
        print(f"\n❌ Corpus validation FAILED: {file_path.name}")
        print(f"   {len(validator.errors)} errors, {len(validator.warnings)} warnings")
        return 1


if __name__ == "__main__":
    sys.exit(main())
